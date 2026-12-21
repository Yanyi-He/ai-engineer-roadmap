"""Simulated external payment service: separate durable ledger, integer cents and atomic limits."""
import sqlite3
import threading
import time

from .agent import AmbiguousOutcome


class RefundGateway:
    def __init__(self, path: str):
        self.db = sqlite3.connect(path, check_same_thread=False, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.fail_after_commit = 0
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, customer TEXT, amount_cents INTEGER, status TEXT);
            CREATE TABLE IF NOT EXISTS refunds (idempotency_key TEXT PRIMARY KEY, order_id TEXT,
                customer TEXT, amount_cents INTEGER, created_at REAL);
        ''')

    def close(self):
        self.db.close()

    def seed_orders(self, orders):
        with self.lock, self.db:
            self.db.executemany('INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?)', orders)

    def get_order(self, order_id):
        with self.lock:
            row = self.db.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
            return dict(row) if row else None

    def refunds_for(self, order_id):
        with self.lock:
            return [dict(row) for row in self.db.execute('SELECT * FROM refunds WHERE order_id = ?', (order_id,))]

    def get_refund(self, idempotency_key):
        with self.lock:
            row = self.db.execute('SELECT * FROM refunds WHERE idempotency_key = ?', (idempotency_key,)).fetchone()
            return dict(row) if row else None

    def issue_refund(self, idempotency_key: str, order_id: str, amount_cents: int, customer: str) -> dict:
        with self.lock:
            # BEGIN IMMEDIATE serializes balance checks across processes, not just threads.
            self.db.execute('BEGIN IMMEDIATE')
            try:
                existing = self.db.execute('SELECT * FROM refunds WHERE idempotency_key = ?', (idempotency_key,)).fetchone()
                if existing:
                    if (existing['order_id'], existing['amount_cents'], existing['customer']) != (order_id, amount_cents, customer):
                        raise ValueError('Idempotency key conflicts with an existing refund payload')
                    result = dict(existing)
                else:
                    order = self.get_order(order_id)
                    if (not order or order['customer'] != customer or order['status'] != 'delivered'
                            or type(amount_cents) is not int or amount_cents <= 0):
                        raise ValueError('Refund is not authorized by the current order record')
                    paid = self.db.execute('SELECT COALESCE(SUM(amount_cents), 0) FROM refunds WHERE order_id = ?',
                                           (order_id,)).fetchone()[0]
                    if paid + amount_cents > order['amount_cents']:
                        raise ValueError('Refund would exceed the remaining order balance')
                    self.db.execute('INSERT INTO refunds VALUES (?, ?, ?, ?, ?)',
                                    (idempotency_key, order_id, customer, amount_cents, time.time()))
                    result = dict(self.db.execute('SELECT * FROM refunds WHERE idempotency_key = ?', (idempotency_key,)).fetchone())
                self.db.commit()
            except Exception:
                self.db.rollback()
                raise
            if self.fail_after_commit:
                self.fail_after_commit -= 1
                raise AmbiguousOutcome('Payment committed but its response was lost')
            return result
