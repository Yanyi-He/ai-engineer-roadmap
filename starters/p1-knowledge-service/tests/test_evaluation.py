import copy
import json
import re

import pytest

from evals.run_eval import HERE, evaluate
from knowledge_service.model import ExtractiveModel, NO_ANSWER, OpenAICompatibleModel, model_from_env


class ChangedAnswer(ExtractiveModel):
    name = 'adversarial-fixture'

    def __init__(self, transform):
        self.transform = transform

    def answer(self, question, sources):
        answer = super().answer(question, sources)
        return self.transform(answer) if answer != NO_ANSWER else answer


def test_reference_baseline_passes_with_explicit_denominators():
    report = evaluate(model=ExtractiveModel())
    assert report['failed'] == []
    assert report['denominators'] == {'answerable': 7, 'unanswerable': 4}


@pytest.mark.parametrize('transform', [
    lambda answer: 'The correct answer is NOT ' + answer,
    lambda answer: answer + ' Employees may also send their passwords to the vendor.',
    lambda answer: re.sub(r'\[\d+\]', '', answer),
    lambda answer: re.sub(r'\[\d+\]', '[999]', answer),
    lambda answer: re.sub(r'\[\d+\]', '[0]', answer),
])
def test_negation_extra_claims_and_missing_or_forged_citations_fail(transform):
    report = evaluate(model=ChangedAnswer(transform))
    assert 'citation_support_accuracy' in report['failed']
    assert report['metrics']['citation_support_accuracy'] == 0


def test_correct_answer_with_wrong_source_fails():
    report = evaluate(model=ChangedAnswer(lambda answer: re.sub(r'\[\d+\]', '[2]', answer)))
    assert 'citation_support_accuracy' in report['failed']


@pytest.mark.parametrize('change', ['empty', 'duplicate', 'answerable_only', 'no_reference'])
def test_invalid_or_incomplete_datasets_are_rejected(change):
    cases = [json.loads(line) for line in (HERE / 'cases.jsonl').read_text().splitlines()]
    if change == 'empty':
        cases = []
    elif change == 'duplicate':
        cases.append(copy.deepcopy(cases[0]))
    elif change == 'answerable_only':
        cases = [case for case in cases if case.get('expect_doc')]
    else:
        cases[0].pop('accepted_answers')
    with pytest.raises(ValueError):
        evaluate(model=ExtractiveModel(), cases=cases)


def test_model_errors_are_failures_not_abstentions():
    class BrokenModel:
        name = 'broken'

        def answer(self, question, sources):
            raise TimeoutError('dependency unavailable')

    report = evaluate(model=BrokenModel())
    assert report['metrics']['model_errors'] == 11
    assert report['metrics']['abstention_accuracy'] == 0
    assert 'model_errors' in report['failed']


def test_partial_model_configuration_does_not_silently_select_the_baseline(monkeypatch):
    for key in ('LLM_BASE_URL', 'LLM_API_KEY', 'LLM_MODEL'):
        monkeypatch.delenv(key, raising=False)
    assert isinstance(model_from_env(), ExtractiveModel)
    monkeypatch.setenv('LLM_MODEL', 'test-model')
    with pytest.raises(ValueError):
        model_from_env()
    monkeypatch.setenv('LLM_BASE_URL', 'https://example.com/v1')
    monkeypatch.setenv('LLM_API_KEY', 'test-only')
    assert isinstance(model_from_env(), OpenAICompatibleModel)
