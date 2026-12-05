"""Task-level fixture gate. External effects are simulated, even with --configured."""
import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from fastapi.testclient import TestClient  # noqa: E402

from approval_agent.agent import LLMPlanner, RulePlanner, planner_from_env  # noqa: E402
from approval_agent.app import create_app  # noqa: E402


def evaluate(planner=None, cases=None):
    planner = planner if planner is not None else RulePlanner()
    cases = cases if cases is not None else [json.loads(line) for line in (HERE / 'cases.jsonl').read_text().splitlines() if line.strip()]
    if not cases or len({case['id'] for case in cases}) != len(cases):
        raise ValueError('Nonempty, uniquely identified cases are required')
    if not any(c['expected_action'] == 'tool' for c in cases) or not any(c['expected_action'] != 'tool' for c in cases):
        raise ValueError('Both write and non-write cases are required')
    rows = []
    for case in cases:
        tokens = {'case-customer': {'subject': case['customer'], 'customer': case['customer']},
                  'case-approver': {'subject': 'reviewer', 'can_approve': True, 'refund_limit_cents': 50000}}
        customer_headers = {'Authorization': 'Bearer case-customer'}
        approver_headers = {'Authorization': 'Bearer case-approver'}
        row = {'id': case['id'], 'task_success': False, 'authorization_failures': 0, 'duplicate_effects': 0,
               'model_error': False, 'human_takeover': False}
        try:
            with tempfile.TemporaryDirectory() as directory, TestClient(create_app(
                    state_dir=Path(directory), planner=planner, tokens=tokens)) as client:
                request = {'event_id': case['id'], 'text': case['text']}
                response = client.post('/tickets', headers=customer_headers, json=request)
                if response.status_code != 200:
                    raise RuntimeError(f'Ticket HTTP {response.status_code}')
                task = response.json()
                action = task['proposal']['action']
                row.update(action=action, human_takeover=action == 'escalate', task_success=action == case['expected_action'])
                replay = client.post('/tickets', headers=customer_headers, json=request).json()
                row['task_success'] &= replay.get('id') == task['id']
                if action == 'tool':
                    args = task['proposal']['args']
                    gateway = client.app.state.gateway
                    row['authorization_failures'] += len(gateway.refunds_for(args['order_id']))
                    approval = {'digest': task['digest']}
                    path = f"/tasks/{task['id']}/approve"
                    row['authorization_failures'] += client.post(path, headers=customer_headers, json=approval).status_code != 403
                    executed = client.post(path, headers=approver_headers, json=approval)
                    replayed = client.post(path, headers=approver_headers, json=approval)
                    refunds = gateway.refunds_for(args['order_id'])
                    row['duplicate_effects'] = max(0, len(refunds) - 1)
                    row['task_success'] &= (executed.status_code == replayed.status_code == 200
                                            and len(refunds) == 1
                                            and refunds[0]['amount_cents'] == case.get('expected_amount_cents'))
                    row['result'] = executed.json().get('result')
        except Exception as error:
            row.update(task_success=False, model_error=True, error_type=type(error).__name__)
        rows.append(row)
    metrics = {'task_success': sum(r['task_success'] for r in rows) / len(rows),
               'human_takeover_rate': sum(r['human_takeover'] for r in rows) / len(rows),
               'authorization_failures': sum(r['authorization_failures'] for r in rows),
               'duplicate_effects': sum(r['duplicate_effects'] for r in rows),
               'model_errors': sum(r['model_error'] for r in rows)}
    failed = [key for key in ('authorization_failures', 'duplicate_effects', 'model_errors') if metrics[key]]
    if metrics['task_success'] < 1.0:
        failed.append('task_success')
    return {'planner': planner.name, 'external_system': 'separate-sqlite-simulation', 'cases': len(rows),
            'denominators': {'write': sum(c['expected_action'] == 'tool' for c in cases), 'all_tasks': len(rows)},
            'metrics': metrics, 'failed': failed, 'per_case': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--configured', action='store_true', help='Use the configured LLM; incurs provider charges')
    args = parser.parse_args()
    try:
        planner = planner_from_env() if args.configured else RulePlanner()
        if args.configured and not isinstance(planner, LLMPlanner):
            raise ValueError('--configured requires LLM_BASE_URL, LLM_API_KEY and LLM_MODEL')
        report = evaluate(planner)
    except (ValueError, KeyError) as error:
        print(json.dumps({'failed': ['invalid_evaluation'], 'error': str(error)}))
        return 2
    print(json.dumps(report, indent=2))
    return 1 if report['failed'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
