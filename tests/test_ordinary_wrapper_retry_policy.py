import json

import pytest

from coordinator_store import Store
from sheet_wrapper_pickup import ordinary_attempts

attempt_feedback = ordinary_attempts.attempt_feedback
attempt_key = ordinary_attempts.attempt_key
registration = ordinary_attempts.registration


REQUEST = {'company_id': 'COMP-0001', 'source_revision': 'a' * 64,
           'failure_fingerprint': 'b' * 64, 'category': 'adapter_regression',
           'evidence_code': 'unhandled_public_job_links', 'cycle_id': 'CYC-000000000001'}


def save_attempt(db, number, *, request=REQUEST, **overrides):
    task = dict(id=f'WRAP-{number:010x}', mode='develop', workflow_version=2,
                sheet_wrapper_request=request, isolated_workspace=True, status='PAUSED_BLOCKED',
                stop_requested=False, inference_session_open=False,
                integration={'work_order': 'ordinary-wrapper/adapter_regression/unhandled_public_job_links'},
                checkpoint={'next_action': 'Check pagination and run the frozen test.'},
                reason='The focused implementation turn produced no verified source change.')
    if number > 1:
        task['ordinary_wrapper_predecessor'] = f'WRAP-{number - 1:010x}'
    task.update(overrides)
    db.execute('INSERT INTO tasks VALUES (?,?)', (task['id'], json.dumps(task)))
    db.execute('INSERT INTO settings VALUES (?,?)', (attempt_key(request, number), json.dumps(task['id'])))
    result = {'ok': True, 'result': {'exit_code': 1, 'output': 'FAILED tests/test_ats.py::test_page_two'}}
    db.execute('INSERT INTO receipts VALUES (?,?,?,?,?,?,?,?)',
               (number, task['id'], 'verify', 'code_test', '{}', json.dumps(result), 'sig', 1000.0))
    return task


@pytest.mark.parametrize('overrides', [
    {'stop_requested': True}, {'inference_session_open': True}, {'status': 'PAUSED'},
    {'status': 'PAUSED_FILES_CHANGED'}, {'status': 'AWAITING_LIVE_VALIDATION'},
    {'status': 'PAUSED_RECOVERY'}, {'reason': 'Awaiting operator approval.'},
    {'reason': 'Worker blocked: login required; next: ask for credentials.'},
    {'reason': 'Public source still lacks usable employer evidence after raw and rendered retrieval: jobs'},
    {'status': 'PAUSED_TEST_FAILURE', 'checkpoint': {'summary': 'HTTP 403 forbidden'}},
    {'status': 'PAUSED_BUDGET', 'checkpoint': {'next_action': 'human verification required'}},

])
def test_holds_owned_or_manually_interrupted_work(tmp_path, overrides):
    with Store(tmp_path / 'tasks').connect() as db:
        task = save_attempt(db, 1, **overrides)
        assert registration(db, REQUEST, now=9999)[0] == task


def test_uncertain_receipts_block_successor_until_settled(tmp_path):
    with Store(tmp_path / 'tasks').connect() as db:
        task = save_attempt(db, 1)
        db.execute('INSERT INTO inference_receipts VALUES (?,?,?,?)',
                   ('request', task['id'], 'UNCERTAIN', '{}'))
        assert registration(db, REQUEST, now=9999)[0] == task
        db.execute("UPDATE inference_receipts SET status='COMPLETED'")
        db.execute("UPDATE receipts SET result=NULL")
        assert registration(db, REQUEST, now=9999)[0] == task


def test_cooldown_advances_across_cycles_and_preserves_test_feedback(tmp_path):
    with Store(tmp_path / 'tasks').connect() as db:
        first = save_attempt(db, 1)
        assert registration(db, REQUEST, now=1059)[0] == first
        assert registration(db, REQUEST, now=1060) == (None, attempt_key(REQUEST, 2), first)
        second = save_attempt(db, 2)
        later = dict(REQUEST, cycle_id='CYC-000000000002')
        assert registration(db, later, now=1119)[0] == second
        assert registration(db, later, now=1120) == (None, attempt_key(later, 3), second)
        details = attempt_feedback(db, second)
        assert details['checkpoint']['next_action'] == second['checkpoint']['next_action']
        assert 'test_page_two' in details['receipts'][0]['output']
        assert details['receipts'][0]['id'] == 2
        third = save_attempt(db, 3, request=later, status='AWAITING_LIVE_VALIDATION')
        assert registration(db, later, now=9999)[0] == third
        assert registration(db, REQUEST, now=9999)[0] == second


@pytest.mark.parametrize('prepared', [True, False])
def test_clean_pause_resumes_exact_request_and_newer_cycle_gets_a_new_task(tmp_path, monkeypatch, prepared):
    import sheet_wrapper_pickup as pickup

    monkeypatch.setenv(pickup.WORKFLOW_SCOPE_ENV, pickup.ORDINARY_SCOPE)
    later = dict(REQUEST, cycle_id='CYC-000000000002')
    with Store(tmp_path / 'tasks').connect() as db:
        first = save_attempt(db, 1, status='PAUSED',
                             reason=pickup.PREPARED if prepared else 'Service stopped at a safe action boundary.',
                             activated_at=None if prepared else 1000)
        assert pickup.automatic_start_allowed(db, first, REQUEST)
        assert not pickup.automatic_start_allowed(db, first, later)
        assert registration(db, later) == (None, attempt_key(later, 2), first)
        db.execute("UPDATE receipts SET result=NULL")
        assert registration(db, later)[0] == first


def test_later_observation_supersedes_closed_negative_check_but_never_a_release(tmp_path):
    store = Store(tmp_path / 'tasks')
    later = dict(REQUEST, cycle_id='CYC-000000000002')
    with store.connect() as db:
        task = save_attempt(db, 1, status='AWAITING_LIVE_VALIDATION')
        folder = store.base / task['id'] / 'ordinary-release'
        folder.mkdir(parents=True)
        report = dict(state='PUBLIC_VALIDATION_HELD', task_id=task['id'], company_id=REQUEST['company_id'],
                      reason='Classic board result range or total changed.')
        (folder / 'status.json').write_text(json.dumps(report))
        assert registration(db, REQUEST)[0] == task
        assert registration(db, later)[2] == task
        assert attempt_feedback(db, task)['prior_validation_observation'] == report['reason']
        (folder / 'status.json').write_text(json.dumps(dict(report, transport_retryable=True)))
        assert registration(db, later)[0] == task
        (folder / 'status.json').write_text(json.dumps(report))
        (folder / 'manifest.json').write_text('{}')
        assert registration(db, later)[0] == task
