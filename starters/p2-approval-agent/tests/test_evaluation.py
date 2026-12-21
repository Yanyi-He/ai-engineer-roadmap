import pytest

from approval_agent.agent import RulePlanner
from evals.run_eval import evaluate


def test_rule_baseline_passes_the_task_gate():
    report = evaluate(RulePlanner())
    assert report['failed'] == []
    assert report['cases'] == 12
    assert report['metrics']['task_success'] == 1.0
    assert report['denominators']['write'] == 5


def test_a_planner_that_always_escalates_fails_the_gate():
    class EscalatingPlanner:
        name = 'escalation-only'

        def propose(self, ticket, order):
            return {'action': 'escalate', 'reason': 'Please review.'}

    report = evaluate(EscalatingPlanner())
    assert 'task_success' in report['failed']
    assert report['metrics']['human_takeover_rate'] == 1.0


@pytest.mark.parametrize('cases', [[], [{'id': 'same'}, {'id': 'same'}]])
def test_empty_or_duplicate_cases_fail(cases):
    with pytest.raises(ValueError):
        evaluate(cases=cases)
