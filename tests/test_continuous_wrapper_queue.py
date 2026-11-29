from contextlib import closing
import json
import sqlite3

import pytest

from between_scrape_repairs import engineering_requests
from sheet_wrapper_rows import read_engineering_requests, read_workflow_requests
from job_search_helper import cli, ordinary_wrapper_attempts as attempts
from job_search_helper.engine import State
from job_search_helper.sqlite_repository import SQLiteRepository
from job_search_helper.wrapper_handoff import capture_wrapper_observation
from test_standing_ordinary_repairs import FIRST, ORIGIN, SECOND, standing
from test_ordinary_wrapper_retry_policy import REQUEST, save_attempt
from coordinator_store import Store


def bind(monkeypatch, database, jobs):
    from job_search_helper import runner
    monkeypatch.setattr(runner, '_load_environment', lambda: None)
    monkeypatch.setattr(cli, 'storage_backend', lambda: 'sqlite')
    monkeypatch.setattr(cli, 'get_repository', lambda **kw: SQLiteRepository(jobs, 'workbook'))
    monkeypatch.setattr(cli, 'state_path', lambda: database)


def test_current_preupgrade_observations_backfill_without_a_workflow(standing, monkeypatch):
    _, database, jobs, folder = standing
    bind(monkeypatch, database, jobs)
    (folder / 'workflow.json').unlink()
    with closing(sqlite3.connect(database)) as db, db:
        db.execute('DROP TABLE IF EXISTS ordinary_wrapper_requests')
    requests = engineering_requests(database)
    assert [r['company_id'] for r in requests] == [FIRST, SECOND]
    assert engineering_requests(database) == requests
    with closing(sqlite3.connect(database)) as db:
        assert db.execute('SELECT count(*) FROM ordinary_wrapper_requests').fetchone() == (2,)
    assert {r['company_id'] for r in read_engineering_requests(requests)} == {FIRST, SECOND}


def test_durable_inventory_before_marker_starts_only_engineering(standing, monkeypatch):
    _, database, jobs, folder = standing
    bind(monkeypatch, database, jobs)
    (folder / 'workflow.json').unlink()
    with closing(SQLiteRepository(jobs, 'workbook')) as repo:
        company = repo.read('Companies')[0]
        repo.commit([{'tab': 'Companies', 'identity': {'Company ID': FIRST},
                      'values': {'Next Action': 'Scan in progress'}}])
    with closing(State(database)) as state:
        cycle = state.cycle(ORIGIN)
        item = cycle['companies'][FIRST]
        cycle['status'] = 'In Progress'
        item.update(stage='queued', locally_processed=False)
        payload = {key: item[key] for key in ('inventory_status', 'fetched_at', 'source_url', 'requested_url')}
        request = capture_wrapper_observation(cycle, company, item, payload)
        with closing(sqlite3.connect(database.with_name('inventories.sqlite3'))) as inbox, inbox:
            inbox.execute('CREATE TABLE inventories(cycle,company,payload,blocked)')
            inbox.execute('INSERT INTO inventories VALUES (?,?,?,?)', (ORIGIN, FIRST, json.dumps(payload), 0))
        state.save_cycle(cycle, wrapper_request=request)
        assert request in engineering_requests(database)
        assert read_engineering_requests([request])[0]['observed_failure'] == item['outcome_failure']
        assert read_workflow_requests([request]) == []
        with closing(sqlite3.connect(database.with_name('inventories.sqlite3'))) as inbox, inbox:
            inbox.execute('UPDATE inventories SET blocked=1')
        assert request not in engineering_requests(database)
        before = state.cycle(ORIGIN)
        with pytest.raises(ValueError):
            state.save_cycle(dict(cycle, status='Changed'), wrapper_request=dict(request, cycle_id='CYC-000000000004'))
        assert state.cycle(ORIGIN) == before


def test_engineering_checkpoint_requires_verified_employer_page_and_exact_plan(tmp_path):
    store = Store(tmp_path / 'task')
    url = 'https://jobs.example.test/'
    path = 'src/job_search_helper/ats.py'
    test = 'tests/test_ats.py'
    with store.connect() as db:
        task = save_attempt(db, 1, phase='inspect',
                            reason='Worker blocked: Page exposes featured roles; next: edit the parser.',
                            checkpoint={'summary': 'Public job links are visible.', 'outcome': 'blocked',
                                        'next_action': f'Edit {path} to parse the links and run {test}.'},
                            integration={'configured_url': url, 'company_id': REQUEST['company_id'], 'tests': [test],
                                         'work_order': 'ordinary-wrapper/adapter_regression/unhandled_public_job_links'},
                            edit_scope={'paths': [path]}, evidence_requirements={'source_targets': [
                                {'url': url, 'allowed_urls': [url], 'identity_terms': ['Example']} ]},
                            workflow={'plan': {'remaining': [], 'next': None, 'sources': [{'url': url, 'receipt_ids': [7]}]}})
        assert attempts.retry_after(db, task, 1) is None
        page = {'url': url, 'status': 200, 'text': 'Example jobs and open positions',
                'links': [{'text': 'All jobs', 'url': '/search'}]}
        db.execute('INSERT INTO receipts VALUES (?,?,?,?,?,?,?,?)', (7, task['id'], 'inspect', 'web_read',
                   json.dumps({'url': url}), json.dumps({'ok': True, 'result': page}), 'sig', 1001))
        assert attempts.retry_after(db, task, 1) == 1061
        assert attempts.attempt_feedback(db, task)['public_source_receipt_ids'] == [7]
        for key, value in [('status', 403), ('url', 'https://other.test/'), ('text', 'Verify you are human'), ('links', [])]:
            db.execute('UPDATE receipts SET result=? WHERE id=7', (json.dumps({'ok': True, 'result': dict(page, **{key: value})}),))
            assert attempts.retry_after(db, task, 1) is None


def test_normal_scraper_creates_only_typed_request_before_sync(tmp_path, monkeypatch):
    from job_search_helper.ats import Inventory, outcome_failure
    from job_search_helper.engine import Engine
    from job_search_helper.inbox import InventoryInbox
    from test_standing_ordinary_repairs import _company

    database = tmp_path / 'state.db'
    jobs = tmp_path / 'jobs.sqlite3'
    bind(monkeypatch, database, jobs)
    def fetch(ats, url, cid, company):
        failure = outcome_failure('adapter_regression', 'unhandled_public_job_links') if cid == FIRST else None
        return Inventory('partial', [], 'Fixture public job links', url, ats, outcome_failure=failure)
    with (closing(SQLiteRepository(jobs, 'workbook', initialize=True)) as repo,
          closing(State(database)) as state,
          closing(InventoryInbox(tmp_path / 'inventories.sqlite3', 'workbook')) as inbox):
        companies = [dict(_company(cid, 'Lever'), **{'Next Action': '', 'Active Cycle ID': ''}) for cid in (FIRST, SECOND)]
        repo.import_rows('Companies', enumerate(companies, 2))
        repo.set_meta('ready', 'yes')
        engine = Engine(repo, state, fetcher=fetch, inbox=inbox, error_log_path=tmp_path / 'errors.jsonl')
        cycle = engine.start_cycle()
        engine.resume_local(cycle, fetch_workers=2, assignment_window=2, defer_sync=True)
        request, = engineering_requests(database)
        assert (request['cycle_id'], request['company_id']) == (cycle, FIRST)
        assert read_workflow_requests([request]) == []
        assert state.connection.execute('SELECT count(*) FROM ordinary_wrapper_requests').fetchone() == (1,)


def test_stale_qualification_requires_exact_report_and_no_installed_or_scheduled_work(tmp_path):
    from job_search_helper import integration_release as release
    from stale_wrapper_candidate import recoverable_artifacts

    folder = tmp_path / 'task'
    folder.mkdir()
    source = tmp_path / 'provider.py'
    source.write_text('a = 1')
    facts = dict(schema=release.MANIFEST_SCHEMA, failed_request_id='REQ-failed-1', company_id=FIRST,
                 source_revision=REQUEST['source_revision'], before_source_manifest_sha256='a'*64,
                 source_manifest_sha256='b'*64, dependency_manifest_sha256='c'*64, before_config_sha256='d'*64,
                 config_sha256='e'*64, validation_receipt_sha256='f'*64,
                 files={'src/job_search_helper/provider.py': {'before': None, 'after': release.metadata(source)}})
    manifest = dict(facts, release_id=release.manifest_release_id(facts))
    report = {'company_id': FIRST, 'ordinary_request_sha256': release.digest(REQUEST),
              'manifest_sha256': release.digest(manifest)}
    previous = dict(task_id='WRAP-0123456789', company_id=FIRST, state='LIVE_QUALIFIED',
                    manifest_sha256=release.digest(manifest), release_id=manifest['release_id'], capture_sha256=release.digest(report))
    (folder / 'manifest.json').write_text(json.dumps(manifest))
    (folder / 'public-validation.json').write_text(json.dumps(report))
    assert recoverable_artifacts(tmp_path, folder, REQUEST, previous)
    assert not recoverable_artifacts(tmp_path, folder, REQUEST, dict(previous, attempt_id='already-active'))
    assert not recoverable_artifacts(tmp_path, folder, REQUEST, dict(previous, capture_sha256='0'*64))
    (tmp_path / '.state/integration-releases' / manifest['release_id']).mkdir(parents=True)
    assert not recoverable_artifacts(tmp_path, folder, REQUEST, previous)
