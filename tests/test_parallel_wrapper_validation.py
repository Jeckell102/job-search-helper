"""Exercise the independent checker while the model has a durable live reservation."""
import json
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, nullcontext
from threading import Event
import time

import pytest
from between_scrape_repairs import sealed_requests
import coding_tools
from coordinator import Coordinator
from job_search_helper.company_events import source_revision
from job_search_helper.engine import State
from job_search_helper.sqlite_repository import SQLiteRepository
import sheet_wrapper_auto_qualification as approvals
import sheet_wrapper_pickup as pickup
import sheet_wrapper_rows as rows
import sheet_wrapper_supervision as supervisor
from test_standing_ordinary_repairs import standing, FIRST, SECOND, _inspect


@pytest.fixture
def work(standing, tmp_path, monkeypatch):
    project, database, jobs, folder = standing
    (folder / 'workflow.json').chmod(0o600)
    # Scrape's bounded repair window expired over an hour before these workers run.
    assert _inspect(standing, now=4000, close=True)['admission_closed']
    requests = sealed_requests(database)
    assert len(requests) == 2
    with closing(SQLiteRepository(jobs, 'workbook', readonly=True)) as repo, closing(State(database)) as state:
        current = rows._local_candidates(repo, state, requests={(r['company_id'],r['cycle_id']):r for r in requests})

    def revision(company_id):
        with closing(SQLiteRepository(jobs, 'workbook', readonly=True)) as repo:
            return source_revision(repo.matches('Companies', {'Company ID': company_id})[0][1])

    coordinator = Coordinator(project / 'dev/wrapper-coder/tasks', company_revision_resolver=revision)
    store = coordinator.store
    baseline = tmp_path / 'baseline'
    (baseline / 'src/job_search_helper').mkdir(parents=True)
    (baseline / 'src/job_search_helper/ats.py').write_text('def inventory(): return []\n')
    (baseline / 'tests').mkdir()
    (baseline / 'tests/test_ats.py').write_text('def test_inventory(): pass\n')
    monkeypatch.setattr(coding_tools, 'ROOT', baseline)
    monkeypatch.setenv(pickup.WORKFLOW_SCOPE_ENV, pickup.ORDINARY_SCOPE)
    pickup.set_enabled(store, True)
    store.configure_queue(False)
    for row in current.values():
        identity = pickup.integration(row)
        for name in (*identity['source_targets'], *identity['tests']):
            target = baseline / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.write_text('def fixture(): return True\n')
    monkeypatch.setattr('sheet_wrapper_baseline.sheet_wrapper_source', lambda *a, **k: nullcontext(baseline))
    tasks = {}
    for company_id in (FIRST, SECOND):
        row = current[company_id]
        task = pickup.create_or_read(coordinator, row, pickup.integration(row))
        task_folder = store.base / task['id']
        task_folder.mkdir(exist_ok=True)
        task.update(status='AWAITING_LIVE_VALIDATION' if company_id == FIRST else 'RUNNING',
                    phase='verify' if company_id == FIRST else 'implement', activated_at=time.time(),
                    inference_session_open=False, manifest={'src/job_search_helper/ats.py': 'a'*64},
                    reason='current candidate')
        with store.connect() as db:
            db.execute('UPDATE tasks SET state=? WHERE id=?', (json.dumps(task), task['id']))
            if company_id == SECOND:
                db.execute("INSERT OR REPLACE INTO settings VALUES('pilot_task',?)",(json.dumps(task['id']),))
        tasks[company_id] = task
    from job_search_helper import cli
    monkeypatch.setattr('job_search_helper.runner._load_environment', lambda: None)
    monkeypatch.setattr(cli, 'storage_backend', lambda: 'sqlite')
    monkeypatch.setattr(cli, 'state_path', lambda: database)
    monkeypatch.setattr(cli, 'get_repository', lambda **_: SQLiteRepository(jobs, 'workbook', readonly=True))
    monkeypatch.setattr(approvals, 'provider_allows_request', lambda *_: True)
    monkeypatch.setattr(supervisor, 'current_row', lambda request:current[request['company_id']])
    return coordinator, project, requests, tasks


def reserve(store, task):
    session = store.start_inference_session(task['id'])
    assert session is not None
    receipt = store.reserve_inference(task['id'], phase='implement', prompt_digest='b'*64, tools_digest='d'*64,
        prompt_tokens=10, output_tokens=350, expected_control_generation=store.control_generation(),
        session_id=session['inference_session_id'])
    assert receipt and receipt['status'] == 'DISPATCHING'
    return receipt


def test_public_check_overlaps_real_generation_and_has_single_owner(work, monkeypatch):
    import ordinary_validation_lane as lane
    coordinator, project, requests, tasks = work
    store = coordinator.store
    validating = tasks[FIRST]
    model_task = tasks[SECOND]
    model_receipt = reserve(store, model_task)
    started, finish = Event(), Event()
    invocations = []

    def public_witness(_coordinator, _project, folder, task_id, request, _row, **_kwargs):
        invocations.append((task_id, request['company_id']))
        assert store.inference_receipt(model_receipt['request_id'])['status'] == 'DISPATCHING'
        started.set()
        assert finish.wait(5)
        return {'state':'LIVE_QUALIFIED','release_id':'REL-'+'a'*24,
                'manifest_sha256':'b'*64,'capture_sha256':'c'*64}

    monkeypatch.setattr(supervisor, 'qualify', public_witness)
    with ThreadPoolExecutor(max_workers=2) as executor:
        check = executor.submit(lane.tick, coordinator, project, requests)
        try:
            assert started.wait(3), check.result() if check.done() else 'witness never started'
            assert store.pilot_task() == model_task['id']
            assert store.start_inference_session(validating['id']) is None
            # A second tick cannot observe/activate the same frozen candidate twice.
            other = executor.submit(lane.tick, coordinator, project, requests)
            assert other.result(timeout=2)
            assert invocations == [(validating['id'], FIRST)]
            assert len(store.unresolved_inferences()) == 1
        finally:
            finish.set()
        assert check.result(timeout=3)
    status = json.loads((store.base / validating['id'] / 'ordinary-release/status.json').read_text())
    assert status['state'] == 'LIVE_QUALIFIED'
    assert store.inference_receipt(model_receipt['request_id'])['status'] == 'DISPATCHING'


def test_engineering_starts_next_task_while_witness_is_blocked(work, monkeypatch):
    import ordinary_validation_lane as lane
    coordinator, project, requests, tasks = work
    store = coordinator.store
    ready = tasks[SECOND]['id']
    with store.connect() as db:
        row = store.get(ready)
        row.update(status='PAUSED', activated_at=None, reason=pickup.PREPARED, phase='baseline', manifest={})
        db.execute('UPDATE tasks SET state=? WHERE id=?', (json.dumps(row), ready))
        db.execute("UPDATE settings SET value='null' WHERE key='pilot_task'")
    reached, unblock = Event(), Event()

    def public_witness(*args, **kwargs):
        reached.set()
        assert unblock.wait(5)
        return {'state':'LIVE_QUALIFIED','release_id':'REL-'+'a'*24,
                'manifest_sha256':'b'*64,'capture_sha256':'c'*64}

    monkeypatch.setattr(supervisor, 'qualify', public_witness)
    with ThreadPoolExecutor(max_workers=2) as pool:
        check = pool.submit(lane.tick, coordinator, project, requests)
        try:
            assert reached.wait(2), check.result() if check.done() else 'validator blocked before witness'
            generation = pool.submit(supervisor.catch_up_ordinary, coordinator, project, requests, lane='engineering')
            result = generation.result(timeout=4)
            assert result['state'] == 'SHEET_WRAPPER_PILOT_QUEUED', result
            assert result['task_id'] == ready and store.pilot_task() == ready
            assert not check.done()
        finally:
            unblock.set()
        assert check.result(timeout=3)


def test_pause_during_public_validation_rejects_witness(work, monkeypatch):
    import ordinary_validation_lane as lane
    coordinator, project, requests, tasks = work
    store = coordinator.store
    task_id = tasks[FIRST]['id']
    def pause_then_return(*args, **kwargs):
        store.pause_task(task_id)
        return {'state':'LIVE_QUALIFIED','release_id':'REL-'+'a'*24,
                'manifest_sha256':'b'*64,'capture_sha256':'c'*64}
    monkeypatch.setattr(supervisor, 'qualify', pause_then_return)
    lane.tick(coordinator, project, requests)
    folder = store.base / task_id
    report = folder / 'ordinary-release/status.json'
    assert not report.exists() or json.loads(report.read_text())['state'] != 'LIVE_QUALIFIED'
    assert store.get(task_id)['stop_requested']
    assert json.loads((folder / 'ordinary-validation-claim.json').read_text())['state'] == 'RELEASED'


def test_transient_witness_failure_waits_and_reuses_frozen_candidate(work, monkeypatch):
    import ordinary_validation_lane as lane
    coordinator, project, requests, tasks = work
    store = coordinator.store
    name = tasks[FIRST]['id']
    observed = []
    clock = [100.0]
    from types import SimpleNamespace
    monkeypatch.setattr(supervisor, 'time', SimpleNamespace(time=lambda: clock[0]))

    def witness(_ctl, _project, folder, task_id, _req, _row, **options):
        observed.append(options['reuse_frozen'])
        if len(observed) == 1:
            (folder / 'candidate').mkdir()
            raise TimeoutError('public source timed out')
        return {'state':'LIVE_QUALIFIED','release_id':'REL-'+'a'*24,
                'manifest_sha256':'b'*64,'capture_sha256':'c'*64}

    monkeypatch.setattr(supervisor, 'qualify', witness)
    held = lane.tick(coordinator, project, requests)
    assert held['state'] == 'PUBLIC_VALIDATION_HELD' and held['transport_retryable']
    clock[0] = held['retry_after'] - 1
    lane.tick(coordinator, project, requests)
    assert observed == [False]
    clock[0] += 1
    resumed = lane.tick(coordinator, project, requests)
    assert resumed['state'] == 'LIVE_QUALIFIED'
    assert observed == [False, 1]
    assert store.pilot_task() == tasks[SECOND]['id']
    assert len(store.receipts(name)) == 0


def test_interrupted_check_recovers_same_task_and_uses_new_observation(work, monkeypatch):
    import ordinary_validation_lane as lane
    coordinator, project, requests, tasks = work
    task_dir = coordinator.store.base / tasks[FIRST]['id']
    folder = task_dir / 'ordinary-release'
    folder.mkdir()
    (folder / 'candidate').mkdir()
    (folder / 'candidate/partial').write_text('first incomplete observation')
    (folder / 'status.json').write_text(json.dumps({'state':'CHECKING_PUBLIC_SOURCE','task_id':tasks[FIRST]['id']}))
    calls = []
    def witness(_c, _p, dest, task_id, request, _row, **kwargs):
        calls.append((task_id, request['company_id']))
        assert not (dest / 'candidate/partial').exists()
        return {'state':'LIVE_QUALIFIED','release_id':'REL-'+'a'*24,
                'manifest_sha256':'b'*64,'capture_sha256':'c'*64}
    monkeypatch.setattr(supervisor, 'qualify', witness)
    assert lane.tick(coordinator, project, requests)['state'] == 'ORDINARY_VALIDATION_REQUEUED'
    assert lane.tick(coordinator, project, requests)['state'] == 'LIVE_QUALIFIED'
    assert calls == [(tasks[FIRST]['id'], FIRST)]
    archives = list(task_dir.glob('interrupted-ordinary-release-*'))
    assert len(archives) == 1 and (archives[0] / 'candidate/partial').exists()


def test_marker_withdrawn_during_witness_prevents_publication(work, monkeypatch):
    import ordinary_validation_lane as lane
    coordinator, project, requests, tasks = work
    def withdraw(*_args, **_kwargs):
        monkeypatch.setattr(rows, 'read_workflow_requests', lambda *_a, **_k: [])
        return {'state':'LIVE_QUALIFIED','release_id':'REL-'+'a'*24,
                'manifest_sha256':'b'*64,'capture_sha256':'c'*64}
    monkeypatch.setattr(supervisor, 'qualify', withdraw)
    lane.tick(coordinator, project, requests)
    path = coordinator.store.base / tasks[FIRST]['id'] / 'ordinary-release/status.json'
    assert not path.exists() or json.loads(path.read_text())['state'] != 'LIVE_QUALIFIED'


def test_queue_works_during_unfinished_scrape_and_after_an_hour_without_a_workflow(standing, monkeypatch):
    from between_scrape_repairs import engineering_requests
    from job_search_helper import cli
    from job_search_helper.wrapper_handoff import capture_wrapper_observation
    from test_standing_ordinary_repairs import ORIGIN

    project, database, jobs, folder = standing
    # Retain the original fixture for inspection, outside the workflow namespace.
    folder.parent.rename(project / 'previous-journals')
    monkeypatch.setattr('job_search_helper.runner._load_environment', lambda: None)
    monkeypatch.setattr(cli, 'storage_backend', lambda: 'sqlite')
    monkeypatch.setattr(cli, 'get_repository', lambda **_: SQLiteRepository(jobs, 'workbook', readonly=True))
    with closing(SQLiteRepository(jobs,'workbook',readonly=True)) as repo, closing(State(database)) as state:
        _, company = repo.matches('Companies', {'Company ID': FIRST})[0]
        cycle = state.cycle(ORIGIN)
        cycle['status'] = 'In Progress'
        item = cycle['companies'][FIRST]
        request = capture_wrapper_observation(cycle, company, item, item)
        assert request and request['company_id'] == FIRST
        state.save_cycle(cycle, wrapper_request=request)
        assert request in engineering_requests(database)
        assert not (database.parent / 'scrape-first-pass').exists()
        cycle['status'] = 'Complete with exceptions'
        state.save_cycle(cycle)
    # Historical fetched_at and no live repair deadline. A restart sees the same request.
    assert request in engineering_requests(database)
    with closing(SQLiteRepository(jobs, 'workbook')) as repo:
        n, company = repo.matches('Companies', {'Company ID': FIRST})[0]
        company['Next Action'] = ''
        repo.import_rows('Companies', [(n,company)])
    assert request not in engineering_requests(database)


def test_validator_process_exit_releases_lease_and_revalidates_same_draft(work, monkeypatch):
    import multiprocessing
    import ordinary_validation_lane as lane

    coordinator, project, requests, tasks = work
    task_id = tasks[FIRST]['id']
    folder = coordinator.store.base / task_id
    context = multiprocessing.get_context('fork')
    started, release = context.Event(), context.Event()

    def interrupted_witness(*args, **kwargs):
        started.set()
        release.wait(10)
        raise AssertionError('The interrupted worker must exit inside its public witness.')

    monkeypatch.setattr(supervisor, 'qualify', interrupted_witness)
    validator = context.Process(target=lane.tick, args=(coordinator, project, requests))
    validator.start()
    try:
        assert started.wait(3)
        assert lane.tick(coordinator, project, requests)['state'] == 'ORDINARY_VALIDATION_BUSY'
        original = json.loads((folder / 'ordinary-validation-claim.json').read_text())
        assert original['task_id'] == task_id and original['pid'] == validator.pid
    finally:
        validator.terminate()
        validator.join(3)
        if validator.is_alive():
            validator.kill()
            validator.join()
    assert validator.exitcode is not None and validator.exitcode < 0
    def next_witness(*_args, **_kwargs):
        return {'state': 'LIVE_QUALIFIED', 'release_id': 'REL-' + 'a' * 24,
                'manifest_sha256': 'b' * 64, 'capture_sha256': 'c' * 64}

    monkeypatch.setattr(supervisor, 'qualify', next_witness)
    assert lane.tick(coordinator, project, requests)['state'] == 'ORDINARY_VALIDATION_REQUEUED'
    result = lane.tick(coordinator, project, requests)
    assert result['state'] == 'LIVE_QUALIFIED' and result['task_id'] == task_id
    claim_file = json.loads((folder / 'ordinary-validation-claim.json').read_text())
    assert claim_file['state'] == 'RELEASED' and claim_file['claim_id'] != original['claim_id']
    assert lane.tick(coordinator, project, requests)['state'] == 'ORDINARY_VALIDATION_WAITING'


@pytest.mark.parametrize('overlap', ['release_during_fetch', 'release_during_seal'])
def test_source_install_and_witness_seal_use_same_short_lease(work, monkeypatch, overlap):
    from types import SimpleNamespace
    import ordinary_validation_lane as lane
    from job_search_helper.qualified_release_owner import UnfinishedScrapeWork
    from sheet_wrapper_activation import release_controls

    coordinator, project, requests, tasks = work
    store = coordinator.store
    witness = tasks[FIRST]
    installer = tasks[SECOND]
    # Qualified B wants to install while the A witness is doing I/O.
    with store.connect() as db:
        installer = dict(installer, status='AWAITING_LIVE_VALIDATION', phase='verify')
        db.execute('UPDATE tasks SET state=? WHERE id=?', (json.dumps(installer), installer['id']))
        db.execute("UPDATE settings SET value='null' WHERE key='pilot_task'")
    candidate = store.base / witness['id'] / 'ordinary-release/candidate'
    candidate.mkdir(parents=True)
    source = project / 'source-measurement'
    source.write_text('original')
    fetch_started, finish_fetch, seal_started, finish_seal = (Event() for _ in range(4))
    checked = []
    sealed = []
    manifest = {'release_id': 'REL-' + 'f' * 24}
    request = witness['sheet_wrapper_request']
    monkeypatch.setenv(approvals.PROVIDER_ENV, 'fixture')
    monkeypatch.setattr(approvals, 'matches_pilot', lambda *_: True)
    monkeypatch.setattr(approvals, '_standing_profile', lambda *_: object())
    monkeypatch.setattr(approvals, '_request_profile', lambda *_: object())
    monkeypatch.setattr(approvals, '_enrolled_owner', lambda *_: nullcontext(SimpleNamespace(tools={})))
    monkeypatch.setattr(approvals, 'canonical_manifest', lambda value: value)
    monkeypatch.setattr(approvals, '_scope_and_origin', lambda *_: {'Company ID': FIRST})
    def measure(*_):
        version = source.read_text()
        checked.append(version)
        if version != 'original':
            raise ValueError('The qualified source baseline changed.')
    monkeypatch.setattr(approvals, '_verify_dispatch_delta', measure)
    def fetch(*_args, **_kwargs):
        fetch_started.set()
        assert finish_fetch.wait(5)
        return {'source': 'fixture'}
    def seal(*_):
        seal_started.set()
        assert finish_seal.wait(5)
        sealed.append(FIRST)
    monkeypatch.setattr(approvals, 'qualify_ordinary', fetch)
    monkeypatch.setattr(approvals, '_receipt', lambda *_: b'fixture receipt')
    monkeypatch.setattr(approvals, '_seal', seal)

    def run_witness():
        with lane.claim(coordinator, witness['id'], request) as acquired:
            assert acquired
            return approvals.qualify_pilot(project, candidate, manifest, request, pilot_request=request)
    def install_lock():
        return release_controls(coordinator, installer['id'], installer['sheet_wrapper_request'])
    with ThreadPoolExecutor(max_workers=1) as pool:
        result = pool.submit(run_witness)
        try:
            assert fetch_started.wait(3)
            if overlap == 'release_during_fetch':
                # Install may finish during network I/O. Its updated source must be
                # remeasured before the old result can authorize a release.
                with install_lock():
                    source.write_text('new')
                finish_fetch.set()
                with pytest.raises(ValueError, match='baseline changed'):
                    result.result(timeout=3)
                assert checked == ['original', 'new']
                assert not sealed
            else:
                finish_fetch.set()
                assert seal_started.wait(3)
                with pytest.raises(UnfinishedScrapeWork):
                    with install_lock():
                        pytest.fail('install entered while qualification was committing')
                finish_seal.set()
                assert result.result(timeout=3) == {'source': 'fixture'}
                assert sealed == [FIRST]
                with install_lock():
                    source.write_text('new')
        finally:
            finish_fetch.set()
            finish_seal.set()
