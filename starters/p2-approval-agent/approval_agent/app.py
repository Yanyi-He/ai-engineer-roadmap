"""Authenticated ticket → version-bound approval → durable, bounded refund execution."""
import hashlib
import hmac
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

from .agent import AmbiguousOutcome, digest, find_order_id, planner_from_env, validate
from .auth import authenticate, token_directory
from .gateway import RefundGateway
from .store import Store

DEMO_ORDERS = [('ORD-1001', 'alice', 12000, 'delivered'), ('ORD-1002', 'bob', 4550, 'shipped'),
               ('ORD-1003', 'carol', 30000, 'delivered')]


class TicketRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    event_id: str = Field(min_length=1, max_length=128)
    text: str = Field(min_length=5, max_length=2000)


class ApprovalRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    digest: str = Field(pattern=r'^[a-f0-9]{64}$')


def create_app(state_dir: Path | None = None, planner=None, tokens: dict | None = None) -> FastAPI:
    state_dir = Path(state_dir if state_dir is not None else os.environ.get('P2_STATE_DIR', '.p2-state'))
    planner = planner if planner is not None else planner_from_env()
    directory, bearer = token_directory(tokens), HTTPBearer(auto_error=False)

    @asynccontextmanager
    async def lifespan(app):
        state_dir.mkdir(parents=True, exist_ok=True)
        app.state.store = Store(str(state_dir / 'workflow.sqlite'))
        app.state.gateway = RefundGateway(str(state_dir / 'payments.sqlite'))
        try:
            app.state.gateway.seed_orders(DEMO_ORDERS)
            yield
        finally:
            app.state.gateway.close()
            app.state.store.close()

    app = FastAPI(title='P2 approval agent', lifespan=lifespan)

    def current_principal(credentials=Depends(bearer)):
        return authenticate(directory, credentials)

    def visible_task(task_id, principal):
        task = app.state.store.get_task(task_id)
        if not task or not (principal.can_approve or principal.customer == task['customer']):
            raise HTTPException(404, 'Task not found')
        return task

    @app.get('/healthz')
    def healthz():
        return {'status': 'ok', 'planner': planner.name}

    @app.post('/tickets')
    def create_ticket(request: TicketRequest, principal=Depends(current_principal)):
        if not principal.customer:
            raise HTTPException(403, 'A customer identity is required')
        store, gateway = app.state.store, app.state.gateway
        request_hash = hashlib.sha256(request.text.encode()).hexdigest()
        try:
            existing = store.find_event(principal.customer, request.event_id, request_hash)
        except ValueError as error:
            raise HTTPException(409, str(error)) from error
        if existing:
            return existing
        order_id = find_order_id(request.text)
        order = gateway.get_order(order_id) if order_id else None
        if order and order['customer'] != principal.customer:
            order = None
        try:
            proposal = planner.propose(request.text, order)
            validate(proposal, order)
        except (ValueError, TypeError, KeyError):
            proposal = {'action': 'escalate', 'reason': 'Planner output did not pass schema or order policy validation.'}
        except OSError as error:
            raise HTTPException(503, 'Planner unavailable; retry with the same event_id') from error
        task = {'id': uuid.uuid4().hex, 'event_id': request.event_id, 'request_hash': request_hash,
                'ticket': request.text, 'customer': principal.customer, 'created_by': principal.subject,
                'status': {'tool': 'awaiting_approval', 'ask_customer': 'needs_info'}.get(proposal['action'], 'answered'),
                'proposal': proposal, 'digest': None, 'version': 1, 'result': None}
        if proposal['action'] == 'tool':
            task['digest'] = digest(proposal, task_id=task['id'], customer=task['customer'], version=task['version'])
        try:
            return store.create_task(task, planner.name)
        except ValueError as error:
            raise HTTPException(409, str(error)) from error

    @app.get('/tasks/{task_id}')
    def get_task(task_id: str, principal=Depends(current_principal)):
        return {**visible_task(task_id, principal), 'events': app.state.store.events(task_id)}

    @app.post('/tasks/{task_id}/approve')
    def approve(task_id: str, request: ApprovalRequest, principal=Depends(current_principal)):
        task = visible_task(task_id, principal)
        store, gateway = app.state.store, app.state.gateway
        if not principal.can_approve:
            store.reject_approval(task_id, principal.subject, 'missing_permission')
            raise HTTPException(403, 'Approval permission is required')
        if principal.subject == task['created_by']:
            store.reject_approval(task_id, principal.subject, 'self_approval')
            raise HTTPException(403, 'The requester cannot approve their own action')
        if task['status'] not in ('awaiting_approval', 'unknown_outcome', 'done'):
            raise HTTPException(409, f"Task is {task['status']}")
        try:
            current = digest(task['proposal'], task_id=task['id'], customer=task['customer'], version=task['version'])
            if not task['digest'] or not hmac.compare_digest(current, task['digest']) or not hmac.compare_digest(current, request.digest):
                raise ValueError('Approval does not match the current action and version')
            args = task['proposal']['args']
            if args['amount_cents'] > principal.refund_limit_cents:
                store.reject_approval(task_id, principal.subject, 'amount_limit')
                raise HTTPException(403, 'Refund exceeds this approver\'s limit')
            if task['status'] == 'done':
                return task
            receipt = gateway.get_refund(task_id)
            if receipt:
                if (receipt['order_id'], receipt['amount_cents'], receipt['customer']) != (
                        args['order_id'], args['amount_cents'], task['customer']):
                    raise ValueError('External receipt does not match the approved action')
                # Reconciliation is a read: a later order-state change must not hide an already committed effect.
                return store.finish(task_id, receipt)
            order = gateway.get_order(args['order_id'])
            validate(task['proposal'], order)
            if not order or order['customer'] != task['customer']:
                raise ValueError('Order ownership changed')
            store.record_approval(task, principal.subject)
            result = gateway.issue_refund(task['id'], args['order_id'], args['amount_cents'], task['customer'])
        except AmbiguousOutcome as error:
            store.mark_unknown(task_id)
            if store.get_task(task_id)['status'] == 'done':
                return store.get_task(task_id)
            raise HTTPException(503, 'Outcome unknown; retry approval with the same task and digest to reconcile') from error
        except (ValueError, KeyError, TypeError) as error:
            store.reject_approval(task_id, principal.subject, 'action_or_state_conflict')
            raise HTTPException(409, str(error)) from error
        return store.finish(task_id, result)

    return app


app = create_app()
