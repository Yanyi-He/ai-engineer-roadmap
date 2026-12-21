"""Persistent workflow state. The external payment ledger uses a separate database."""
import json
import sqlite3
import threading
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY, event_id TEXT NOT NULL, request_hash TEXT NOT NULL,
    ticket TEXT, customer TEXT NOT NULL, created_by TEXT, status TEXT, proposal TEXT,
    digest TEXT, version INTEGER NOT NULL, result TEXT, UNIQUE(customer, event_id)
);
CREATE TABLE IF NOT EXISTS events (task_id TEXT, at REAL, event TEXT, detail TEXT);
"""
FIELDS = ('id', 'event_id', 'request_hash', 'ticket', 'customer', 'created_by', 'status', 'proposal', 'digest', 'version', 'result')


class Store:
    def __init__(self, path: str):
        self.db = sqlite3.connect(path, check_same_thread=False, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    @staticmethod
    def decode(row):
        if row is None:
            return None
        task = dict(row)
        task['proposal'], task['result'] = json.loads(task['proposal']), json.loads(task['result'])
        return task

    def get_task(self, task_id):
        with self.lock:
            return self.decode(self.db.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone())

    def find_event(self, customer, event_id, request_hash):
        with self.lock:
            task = self.decode(self.db.execute('SELECT * FROM tasks WHERE customer = ? AND event_id = ?',
                                               (customer, event_id)).fetchone())
        if task and task['request_hash'] != request_hash:
            raise ValueError('Event ID was already used with a different payload')
        return task

    def create_task(self, task, planner_name):
        values = [json.dumps(task[key]) if key in ('proposal', 'result') else task[key] for key in FIELDS]
        with self.lock, self.db:
            inserted = self.db.execute('INSERT INTO tasks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) '
                                       'ON CONFLICT(customer, event_id) DO NOTHING', values).rowcount
            if inserted:
                self.log(task['id'], 'proposed', {'planner': planner_name, 'action': task['proposal']['action']})
            return self.find_event(task['customer'], task['event_id'], task['request_hash'])

    def record_approval(self, task, approver):
        # A competing worker or proposal edit must not authorize a different snapshot.
        with self.lock, self.db:
            matched = self.db.execute(
                "UPDATE tasks SET status = status WHERE id = ? AND version = ? AND digest = ? AND proposal = ? "
                "AND status IN ('awaiting_approval', 'unknown_outcome')",
                (task['id'], task['version'], task['digest'], json.dumps(task['proposal']))).rowcount
            if not matched:
                raise ValueError('Task changed; reload and obtain approval for its current version')
            self.log(task['id'], 'approved', {'approver': approver, 'digest': task['digest'], 'version': task['version']})

    def mark_unknown(self, task_id):
        with self.lock, self.db:
            if self.db.execute("UPDATE tasks SET status = 'unknown_outcome' WHERE id = ? AND status = 'awaiting_approval'",
                               (task_id,)).rowcount:
                self.log(task_id, 'outcome_unknown')

    def reject_approval(self, task_id, approver, reason):
        with self.lock, self.db:
            self.log(task_id, 'approval_rejected', {'approver': approver, 'reason': reason})

    def finish(self, task_id, result):
        with self.lock, self.db:
            if self.db.execute("UPDATE tasks SET status = 'done', result = ? WHERE id = ? AND status != 'done'",
                               (json.dumps(result), task_id)).rowcount:
                self.log(task_id, 'executed', {'refund': result['idempotency_key']})
            return self.get_task(task_id)

    def log(self, task_id, event, detail=None):
        # Called within the caller's transaction so state and its audit entry commit together.
        self.db.execute('INSERT INTO events VALUES (?, ?, ?, ?)', (task_id, time.time(), event, json.dumps(detail)))

    def events(self, task_id):
        with self.lock:
            rows = self.db.execute('SELECT at, event, detail FROM events WHERE task_id = ? ORDER BY rowid', (task_id,)).fetchall()
            return [{**dict(row), 'detail': json.loads(row['detail'])} for row in rows]
