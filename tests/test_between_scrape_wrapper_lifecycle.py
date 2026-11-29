"""Exercise durable wrapper pickup with disposable local scopes and company records."""
from contextlib import closing
import json

import pytest

import sheet_wrapper_activation as activation
import sheet_wrapper_rows as rows
import sheet_wrapper_supervision as supervision
from between_scrape_repairs import sealed_requests
from job_search_helper import workflow_repair as repair
from job_search_helper.company_events import source_revision
from job_search_helper.engine import State
from job_search_helper.sqlite_repository import SQLiteRepository
from job_search_helper.wrapper_handoff import capture_wrapper_observation, wrapper_marker
from test_standing_ordinary_repairs import FIRST, ORIGIN, SECOND, _inspect, standing
from test_standing_wrapper_host import host


@pytest.mark.parametrize('release_result', ['WAITING_FOR_SCRAPER', 'WAITING_FOR_QUEUE', 'STATUS_SNAPSHOT_BUSY',
                                             'OUTCOME_DELIVERY_PENDING', 'WAITING_FOR_RETRY_OUTCOME'])
def test_completed_scope_survives_new_scrape_and_busy_release(standing, tmp_path, monkeypatch, release_result):
    project, database, jobs, folder = standing
    (folder / 'workflow.json').chmod(0o600)
    assert _inspect(standing, now=101, close=True)['admission_closed']
    old = dict((r['company_id'], r) for r in sealed_requests(database))
    assert set(old) == {FIRST, SECOND}

    # The new scrape refreshes one company's observation. The other still has
    # an exact, outstanding marker from the earlier completed scrape.
    later = 'CYC-000000000004'
    next_id = 'run-' + 'b' * 32
    new_folder = folder.parent / next_id
    with closing(SQLiteRepository(jobs, 'workbook')) as repo, closing(State(database)) as state:
        number, company = repo.matches('Companies', {'Company ID': SECOND})[0]
        company.update({'Active Cycle ID': later, 'Next Action': wrapper_marker(later)})
        repo.import_rows('Companies', [(number, company)])
        item = state.cycle(ORIGIN)['companies'][SECOND]
        cycle = {'id': later, 'start_request_id': 'next-scrape', 'status': 'Complete with exceptions',
                 'all': True, 'companies': {SECOND: item}}
        capture_wrapper_observation(cycle, company, item, item)
        state.save_cycle(cycle)
    saved = json.loads((folder / 'workflow.json').read_text())
    repair._write_json(new_folder / 'workflow.json', dict(saved, workflow_id=next_id, cycle_id=later))
    repair._write_json(folder.parent / 'latest.json', {'workflow': str(new_folder / 'workflow.json')})
    repair.inspect_window(project, database, jobs, 'workbook', next_id, later, completion=None, close=True, now=lambda: 110)
    requests = sealed_requests(database)
    assert {(r['company_id'], r['cycle_id']) for r in requests} == {
        (FIRST, ORIGIN), (SECOND, ORIGIN), (SECOND, later)}
    monkeypatch.setattr(rows.cli, 'storage_backend', lambda: 'sqlite')
    monkeypatch.setattr(rows.cli, 'state_path', lambda: database)
    monkeypatch.setattr(rows.cli, 'get_repository',
                        lambda **_: SQLiteRepository(jobs, 'workbook', readonly=True))
    monkeypatch.setattr('job_search_helper.runner._load_environment', lambda: None)

    coordinator = host(tmp_path, monkeypatch)
    task = 'WRAP-0123456789'
    release = coordinator.store.base / task / 'ordinary-release'
    release.mkdir(parents=True)
    (release / 'status.json').write_text(json.dumps({'state': 'LIVE_QUALIFIED'}))
    monkeypatch.setattr(supervision, 'waiting_tasks', lambda _: [(task, old[FIRST])])
    monkeypatch.setattr(activation, 'continue_if_admitted', lambda *_, **__: {'state': release_result})
    chosen = []

    def queue(_coordinator, _project, *, reader):
        work = reader(already_handled=lambda row: row['company_id'] == FIRST)
        chosen.extend((row['company_id'], row['cycle_id']) for row in work)
        return {'state': 'SHEET_WRAPPER_PILOT_QUEUED'} if work else {'state': 'SHEET_WRAPPER_WAITING'}

    monkeypatch.setattr(supervision, 'pickup', queue)
    assert supervision.catch_up_between_scrapes(coordinator, project, database)['state'] == 'SHEET_WRAPPER_PILOT_QUEUED'
    assert chosen == [(SECOND, later)]

    with closing(SQLiteRepository(jobs, 'workbook')) as repo:
        number, company = repo.matches('Companies', {'Company ID': SECOND})[0]
        company['Next Action'] = ''
        repo.import_rows('Companies', [(number, company)])
    assert supervision.catch_up_between_scrapes(coordinator, project, database)['state'] == 'WORKFLOW_WRAPPER_WAITING_FOR_RELEASE'
    assert chosen == [(SECOND, later)]


def test_two_failed_drafts_retry_same_marker_then_stop_after_passing_inventory(standing, tmp_path, monkeypatch):
    import subprocess
    import sys
    from threading import Event
    from types import SimpleNamespace

    import coding_tools
    import sheet_wrapper_pickup as pickup
    from coordinator_store import Store

    project, database, jobs, folder = standing
    (folder / 'workflow.json').chmod(0o600)
    assert _inspect(standing, now=101, close=True)['admission_closed']
    request = next(r for r in sealed_requests(database) if r['company_id'] == FIRST)
    with closing(SQLiteRepository(jobs, 'workbook', readonly=True)) as repo, closing(State(database)) as state:
        row = rows._local_candidates(repo, state, requests={(FIRST, ORIGIN): request})[FIRST]

    baseline = tmp_path / 'baseline'
    source_path = 'src/job_search_helper/ats.py'
    (baseline / source_path).parent.mkdir(parents=True)
    (baseline / source_path).write_text('def inventory(listings):\n    return []\n')
    (baseline / 'tests').mkdir()
    test_path = 'tests/test_ats.py'
    (baseline / test_path).write_text(
        "from runpy import run_path\n"
        f"inventory = run_path({source_path!r})['inventory']\n"
        "records = [{'title':'Engineer','kind':'job'}, {'title':'Apply','kind':'link'}, "
        "{'title':'Technician','kind':'job'}]\n"
        "assert inventory(records) == ['Engineer', 'Technician'], 'incomplete inventory'\n")
    monkeypatch.setattr(coding_tools, 'ROOT', baseline)
    monkeypatch.setenv(pickup.WORKFLOW_SCOPE_ENV, pickup.ORDINARY_SCOPE)
    def current_revision(company_id):
        with closing(SQLiteRepository(jobs, 'workbook', readonly=True)) as repo:
            return source_revision(repo.matches('Companies', {'Company ID': company_id})[0][1])

    store = Store(project / 'dev/wrapper-coder/tasks', company_revision_resolver=current_revision)
    pickup.set_enabled(store, True)
    coordinator = SimpleNamespace(store=store, stop=Event(), assignment=lambda spec: {
        **spec, 'tests': [test_path], 'workflow_version': 2, 'authorization_version': 1,
        'evidence_requirements': {}})
    identity = pickup.integration(row)
    attempts = []
    for expression in ("[]", "[listings[0]['title']]", "[r['title'] for r in listings if r['kind'] == 'job']"):
        task = pickup.create_or_read(coordinator, row, identity)
        assert task and task['id'] not in attempts
        if attempts:
            assert task['ordinary_wrapper_predecessor'] == attempts[-1]
            history = task['ordinary_failure_evidence']['prior_wrapper_attempts']
            assert [entry['task_id'] for entry in history] == attempts
            assert 'incomplete inventory' in history[-1]['receipts'][0]['output']
        attempts.append(task['id'])
        candidate = tmp_path / task['id']
        (candidate / source_path).parent.mkdir(parents=True)
        (candidate / source_path).write_text(f'def inventory(listings):\n    return {expression}\n')
        result = subprocess.run([sys.executable, '-I', str(baseline / test_path)], cwd=candidate,
                                capture_output=True, text=True, check=False)
        passed = len(attempts) == 3
        assert result.returncode == (0 if passed else 1)
        tool_report = {'ok': True, 'result': {'exit_code': result.returncode, 'output': result.stderr}}
        task.update(status='AWAITING_LIVE_VALIDATION' if passed else 'PAUSED_TEST_FAILURE',
                    phase='verify', reason='candidate verification', stop_requested=False,
                    inference_session_open=False)
        with store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('INSERT INTO receipts(task,phase,name,arguments,result,signature,created) '
                       'VALUES (?,?,?,?,?,?,?)', (task['id'], 'verify', 'acceptance_test', '{}',
                                                  json.dumps(tool_report), 'acceptance', 1.0))
            db.execute('UPDATE tasks SET state=? WHERE id=?', (json.dumps(task), task['id']))
        selected = repair._task(project, request, ordinary=True)
        assert selected == (task if passed else None)
    assert pickup.create_or_read(coordinator, row, identity)['id'] == attempts[-1]
    assert supervision.waiting_tasks(store) == [(attempts[-1], request)]
    assert len(sealed_requests(database)) == 2


def test_operator_paused_validated_draft_is_excluded_from_release_queue(tmp_path):
    from coordinator_store import Store
    import sheet_wrapper_pickup as pickup
    from test_standing_wrapper_host import request

    store = Store(tmp_path / 'tasks')
    selected = request('COMP-0042')
    task_id = 'WRAP-123456789a'
    state = dict(id=task_id, sheet_wrapper_request=selected, status='AWAITING_LIVE_VALIDATION',
                 stop_requested=False)
    with store.connect() as db:
        db.execute('INSERT INTO tasks VALUES (?,?)', (task_id, json.dumps(state)))
        db.execute('INSERT INTO settings VALUES (?,?)', (pickup.registry_key(selected), json.dumps(task_id)))
    assert supervision.waiting_tasks(store) == [(task_id, selected)]
    state = store.pause_task(task_id)
    assert state['stop_requested'] and state['status'] == 'AWAITING_LIVE_VALIDATION'
    assert supervision.waiting_tasks(store) == []
