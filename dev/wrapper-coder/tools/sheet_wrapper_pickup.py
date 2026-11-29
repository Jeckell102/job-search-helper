"""Admit one verified ordinary Companies marker to the candidate-only pilot lane."""
from contextvars import ContextVar
from hashlib import sha256
import json
import os
import re

try:
    import job_search_helper.ordinary_wrapper_attempts as ordinary_attempts
except ModuleNotFoundError as exc:
    if exc.name != 'job_search_helper.ordinary_wrapper_attempts':
        raise
    import ordinary_wrapper_attempts as ordinary_attempts

import coding_tools
from coordinator_inference import InferenceStore
from job_search_helper.wrapper_handoff import (allows_ordinary_wrapper_successor, allows_scoped_wrapper_successor,
                                                ordinary_wrapper_successor_receipts)
from coordinator_acceptance import digest
from coordinator_identity import canonical_identity, ordinary_company_module, worker_assignment
from coordinator_workspace import BATCH_SOURCE_OVERRIDE


AUTOMATIC_START = ContextVar('ordinary_wrapper_automatic_start', default=None)
CONTROL = 'sheet_wrapper_pickup_enabled'
CONTROL_SCOPE = 'sheet_wrapper_pickup_scope'
WORKFLOW_SCOPE_ENV = 'WRAPPER_WORKFLOW_REPAIR_PILOT'
SUCCESSFACTORS_SCOPE = 'successfactors'
ORDINARY_SCOPE = 'ordinary'
MANAGED_SCOPES = {SUCCESSFACTORS_SCOPE, ORDINARY_SCOPE}
VICOR_COMPANY = 'COMP-0737'
PREPARED = 'Fresh ordinary wrapper request prepared for first pilot activation.'
CATEGORIES = {'adapter_regression', 'pagination_regression', 'full_description_regression'}
MODULES = {name: name for name in (
    'acquiretm', 'adp', 'bamboohr', 'icims', 'paycom', 'paylocity', 'successfactors',
    'taleo', 'ukg', 'workday',
)}
MODULES.update({'rippling': 'shared_boards', 'breezy hr': 'shared_boards', 'breezyhr': 'shared_boards'})

# The old operator pilots used a different fingerprint schema. Match their
# recorded work orders only to the same company/revision and exact symptom.
KNOWN_OBSERVATIONS = {
    'breezy_embraer_brand_heading': ('shared_boards', ('breezy-embraer-brand-heading-v1',)),
    'successfactors_crown_listing_range_missing': ('successfactors', ('successfactors-crown-listing-range-v1',)),
    'successfactors_ats_listing_range_missing': ('successfactors', (
        'successfactors-ats-sitemap-parser-v1', 'successfactors-ats-job-path-v1')),
    'acquiretm_updatepanel_premature_read': ('acquiretm', ()),
}
SETTLED = {'AWAITING_LIVE_VALIDATION', 'LIVE_VALIDATED', 'PAUSED_TEST_FAILURE',
           'PAUSED_BUDGET', 'PAUSED_BLOCKED', 'PAUSED_ERROR', 'PAUSED_NO_PROGRESS',
           'PAUSED_FILES_CHANGED'}
STALE_SOURCE = 'Company revision is no longer current; obtain a new held repair from the current Company record.'
CLEAN_STOP = {'Service stopped at a safe action boundary.', 'Stopped at a safe action boundary.'}



def enabled(db):
    settings = {key: json.loads(value) for key, value in db.execute(
        'SELECT key, value FROM settings WHERE key IN (?, ?)', (CONTROL, CONTROL_SCOPE))}
    scope = os.environ.get(WORKFLOW_SCOPE_ENV)
    return (settings.get(CONTROL_SCOPE) == (scope if scope in MANAGED_SCOPES else None)
            and settings.get(CONTROL, True) is True)


def set_enabled(store, value):
    with store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('INSERT OR REPLACE INTO settings VALUES (?,?)', (CONTROL, json.dumps(value)))
        scope = os.environ.get(WORKFLOW_SCOPE_ENV)
        if value and scope in MANAGED_SCOPES:
            db.execute('INSERT OR REPLACE INTO settings VALUES (?,?)', (CONTROL_SCOPE, json.dumps(scope)))
        elif value:
            db.execute('DELETE FROM settings WHERE key=?', (CONTROL_SCOPE,))
        slot = db.execute("SELECT state FROM tasks WHERE id=(SELECT json_extract(value,'$') FROM settings WHERE key='pilot_task')").fetchone()
        if not value and slot and json.loads(slot[0]).get('sheet_wrapper_request'):
            store._pause_pilot(db, 'Sheet wrapper pickup paused by operator.')
        store._bump_control_generation(db)
    return {'ok': True, 'enabled': value, 'text': 'Sheet wrapper pickup ' + ('enabled.' if value else 'paused.')}


def registry_key(row, *, successor=False):
    if (not re.fullmatch(r'COMP-\d{4,}', row['company_id'])
            or not re.fullmatch(r'[0-9a-f]{64}', row['source_revision'])
            or not re.fullmatch(r'[0-9a-f]{64}', row['failure_fingerprint'])
            or not re.fullmatch(r'CYC-[0-9A-F]{12}', row['cycle_id'])
            or row['category'] not in CATEGORIES
            or not re.fullmatch(r'[a-z][a-z0-9_]{0,95}', row['evidence_code'])):
        raise ValueError('Invalid ordinary wrapper request identity.')
    fields = [row[k] for k in ('company_id', 'source_revision', 'failure_fingerprint')]
    prefix = 'ordinary_wrapper_request:successor:' if successor else 'ordinary_wrapper_request:'
    return prefix + sha256(json.dumps(fields).encode()).hexdigest()


def _registry_state(db, key):
    result = db.execute('SELECT t.state FROM settings s JOIN tasks t ON t.id=json_extract(s.value,\'$\') '
                        'WHERE s.key=?', (key,)).fetchone()
    return json.loads(result[0]) if result else None


def _registration(db, row):
    if os.environ.get(WORKFLOW_SCOPE_ENV) == ORDINARY_SCOPE:
        request = {k: row[k] for k in ('company_id', 'cycle_id', 'category', 'evidence_code',
                                        'source_revision', 'failure_fingerprint')}
        return ordinary_attempts.registration(db, request)
    primary_key = registry_key(row)
    prior = _registry_state(db, primary_key)
    successor_key = registry_key(row, successor=True)
    successor = _registry_state(db, successor_key)
    request = {key: row[key] for key in (
        'company_id', 'cycle_id', 'source_revision', 'failure_fingerprint', 'category', 'evidence_code')}
    if successor is not None:
        if prior is None:
            raise ValueError('Ordinary wrapper successor has no preserved predecessor.')
        if prior.get('sheet_wrapper_request') == request:
            return prior, primary_key, None
        return successor, successor_key, prior
    if (scoped_vicor(row) and allows_scoped_wrapper_successor(prior, request)
            or os.environ.get(WORKFLOW_SCOPE_ENV) == ORDINARY_SCOPE
            and allows_ordinary_wrapper_successor(prior, request)
            and ordinary_wrapper_successor_receipts(db, prior)):
        return None, successor_key, prior
    return prior, primary_key, None


def registered(db, row):
    return _registration(db, row)[0]


def prior_engineering_tasks(db, row):
    work_orders = KNOWN_OBSERVATIONS.get(row['evidence_code'], (None, ()))[1]
    if not work_orders:
        return []
    previous = db.execute(
        'SELECT t.state FROM repair_intake r JOIN tasks t ON r.task_id=t.id '
        'WHERE r.company_id=? AND r.source_revision=? ORDER BY t.rowid DESC',
        (row['company_id'], row['source_revision']))
    tasks = []
    for (raw,) in previous:
        state = json.loads(raw)
        if (state.get('integration', {}).get('work_order') in work_orders
                and (state.get('calls', 0) > 0 or state.get('stop_requested'))
                and state['status'].startswith('PAUSED')):
            tasks.append(state)
    return tasks


def engineering_attempt_summary(db, task):
    summary = {
        'task_id': task['id'], 'status': task['status'], 'reason': task['reason'],
        'work_order': task['integration']['work_order'],
        'worker_checkpoint': str((task.get('checkpoint') or {}).get('summary', ''))[:800],
    }
    last_test = db.execute(
        "SELECT id,result FROM receipts WHERE task=? AND result IS NOT NULL "
        "AND name IN ('code_test','acceptance_test') ORDER BY id DESC LIMIT 1",
        (task['id'],),
    ).fetchone()
    if last_test:
        result = json.loads(last_test[1]).get('result') or {}
        failures = [line[:180] for line in str(result.get('output') or '').splitlines()
                    if line.startswith('FAILED tests/')]
        summary['last_test'] = {'receipt': last_test[0], 'exit_code': result.get('exit_code'),
                                'failed_tests': failures[:5]}
    return summary


def prior_engineering_attempt(db, row):
    tasks = prior_engineering_tasks(db, row)
    if os.environ.get(WORKFLOW_SCOPE_ENV) != ORDINARY_SCOPE or not row.get('observed_failure'):
        return bool(tasks)
    # A newly observed failure can use the ordinary workflow after a completed
    # engineering attempt. Explicit pauses and uncertain actions retain ownership.
    for task in tasks:
        if (task['status'] not in {'PAUSED_TEST_FAILURE', 'PAUSED_BUDGET', 'PAUSED_NO_PROGRESS'}
                or task.get('stop_requested') or task.get('inference_session_open')
                or InferenceStore._inference_pending(db, task['id'])
                or db.execute('SELECT 1 FROM receipts WHERE task=? AND result IS NULL LIMIT 1',
                              (task['id'],)).fetchone()):
            return True
    return False


def unused(state):
    return (state['status'] == 'PAUSED' and state['reason'] == PREPARED
            and not state['stop_requested'] and state['activated_at'] is None)


def scoped_vicor(row):
    return (os.environ.get(WORKFLOW_SCOPE_ENV) == SUCCESSFACTORS_SCOPE
            and row.get('company_id') == VICOR_COMPANY)


def legacy_tennant(row):
    return (row.get('company_id') == 'COMP-0594'
            and os.environ.get(WORKFLOW_SCOPE_ENV) != ORDINARY_SCOPE)


def classic_assignment(row):
    if os.environ.get(WORKFLOW_SCOPE_ENV) == ORDINARY_SCOPE:
        from sheet_provider_profile import provider_assignment
        return provider_assignment(row)
    return None


def modern_assignment(row):
    if os.environ.get(WORKFLOW_SCOPE_ENV) == ORDINARY_SCOPE:
        from sheet_modern_provider import provider_assignment
        return provider_assignment(row)
    return None


def integration(row):
    tests = ['tests/test_ats.py']
    targets = ['src/job_search_helper/ats.py']
    known = KNOWN_OBSERVATIONS.get(row['evidence_code'])
    module = known[0] if known else MODULES.get(row['ats_source'].strip().casefold())
    if module:
        tests.append(f'tests/test_{module}.py')
        targets.append(f'src/job_search_helper/{module}.py')
    provider = modern_assignment(row) or classic_assignment(row)
    if provider is not None:
        targets = provider['source_targets']
        tests = provider['tests']
    if (os.environ.get(WORKFLOW_SCOPE_ENV) == ORDINARY_SCOPE and row['category'] == 'pagination_regression'
            and row['ats_source'].strip().casefold() == 'successfactors'):
        board = (row['company_id'], row['company'], row['official_careers_url'], row['evidence_code'])
        if board == ('COMP-0573', 'ATS Corporation', 'https://jobs.atsautomation.com/',
                     'successfactors_ats_listing_range_missing'):
            targets = ['src/job_search_helper/ats_job_path.py']
            tests.extend(['tests/test_ats_sitemap_parser.py', 'tests/test_ats_job_path_examples.py'])
        elif board == ('COMP-0588', 'Crown Equipment', 'https://us-careers.crown.com/',
                       'successfactors_crown_listing_range_missing'):
            targets = ['src/job_search_helper/successfactors.py']
            tests.append('tests/test_crown_sitemap.py')
    if legacy_tennant(row):
        from sheet_tennant_provider import fixture_scope
        if not fixture_scope(row):
            raise ValueError('Tennant requires its qualified classic listing and ordinary failure.')
        targets = ['src/job_search_helper/ats.py']
        tests = ['tests/test_ats.py', 'tests/test_tennant_ordinary.py']
    if scoped_vicor(row):
        from sheet_provider_profile import vicor_fixture_scope
        if not vicor_fixture_scope(row):
            raise ValueError('Vicor requires its qualified board and ordinary listing failure.')
        targets = ['src/job_search_helper/ats.py']
        tests = ['tests/test_ats.py', 'tests/test_successfactors.py', 'tests/test_vicor_ordinary.py']
    if row['company_id'] == 'COMP-0742':
        from sheet_congatec_provider import fixture_scope
        if fixture_scope(row):
            tests.append('tests/test_congatec_ordinary.py')
    if (row['company_id'] == 'COMP-0604' and row['company'] == 'Krones'
            and row['official_careers_url'] == 'https://workfor.kronesusa.com/go/View-All-Jobs/9284400/'
            and row['category'] == 'adapter_regression' and module == 'successfactors'
            and row['evidence_code'] == 'unhandled_public_job_links'):
        tests.append('tests/test_krones_ordinary.py')
    return {
        'company_id': row['company_id'], 'company': row['company'],
        'configured_url': row['official_careers_url'], 'tests': tests, 'source_targets': targets,
        'ats': row['ats_source'], 'work_order': 'ordinary-wrapper/' + row['category'] + '/' + row['evidence_code'],
    }


def create_or_read(coordinator, row, identity):
    store = coordinator.store
    with store.connect() as db:
        existing = registered(db, row)
    if existing:
        return existing
    if row['company_id'] == 'COMP-0742' and os.environ.get(WORKFLOW_SCOPE_ENV) != ORDINARY_SCOPE:
        from sheet_congatec_provider import fixture_scope
        if not fixture_scope(row) or 'tests/test_congatec_ordinary.py' not in identity['tests']:
            raise ValueError('congatec requires its qualified source and assigned company regression.')
    spec = coordinator.assignment({'mode': 'develop', 'max_sessions': 10,
                                   'integration': identity, 'objective': worker_assignment(identity)})
    state = store.new_state(**spec)
    # Frozen tests remain available to both test runners. Only application
    # source is editable in this candidate workspace.
    paths = list(identity['source_targets'])
    if legacy_tennant(row) or scoped_vicor(row) or modern_assignment(row) is not None or classic_assignment(row) is not None:
        if identity != integration(row):
            raise ValueError('This company requires its reviewed dispatch-only assignment.')
    elif row['category'] == 'adapter_regression':
        paths.append(ordinary_company_module(row['company_id']))
    paths.sort()
    state.update(isolated_workspace=True, status='PAUSED', reason=PREPARED,
                 edit_scope={'paths': paths, 'version': 1, 'digest': digest(paths), 'history': []},
                 sheet_wrapper_request={k: row[k] for k in (
                     'company_id', 'cycle_id', 'source_revision', 'failure_fingerprint', 'category', 'evidence_code')})
    if 'observed_failure' in row:
        state['ordinary_failure_evidence'] = row['observed_failure']
    with store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        existing, key, prior = _registration(db, row)
        if existing:
            return existing
        if not enabled(db) or coordinator.stop.is_set() or prior_engineering_attempt(db, row):
            return None
        store._require_current_repair_revision(state)
        history = prior_engineering_tasks(db, row)
        if history:
            evidence = dict(state['ordinary_failure_evidence'])
            evidence['previous_engineering_attempts'] = [
                engineering_attempt_summary(db, task) for task in history[:3]
            ]
            state['ordinary_failure_evidence'] = evidence
        if prior is not None:
            state['ordinary_wrapper_predecessor'] = prior['id']
            if os.environ.get(WORKFLOW_SCOPE_ENV) == ORDINARY_SCOPE:
                number = 2 if ':successor:' in key else int(key.split(':')[2])
                state['ordinary_wrapper_attempt'] = number
                evidence = dict(state.get('ordinary_failure_evidence') or {})
                recent = (prior.get('ordinary_failure_evidence') or {}).get('prior_wrapper_attempts', [])
                evidence['prior_wrapper_attempts'] = [*recent[-2:], ordinary_attempts.attempt_feedback(db, prior)]
                tested = prior.get('prior_tested_candidate')
                if tested:
                    baseline = state['assignment_baseline']['manifest']
                    evidence['previous_verified_candidate'] = {**tested, 'paths': {
                        name: {k: v for k, v in info.items() if k != 'reference_diff' or baseline.get(name) == info['before']}
                        for name, info in tested['paths'].items() if name in state['edit_scope']['paths']}}
                state['ordinary_failure_evidence'] = evidence
        db.execute('INSERT INTO tasks VALUES (?,?)', (state['id'], json.dumps(state)))
        db.execute('INSERT INTO settings VALUES (?,?)', (key, json.dumps(state['id'])))
    return state


def release_finished_slot(store, *, clean_shutdown=False):
    """A finished ordinary task no longer owns the lane; keep its full history."""
    with store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute("SELECT state FROM tasks WHERE id=(SELECT json_extract(value,'$') FROM settings WHERE key='pilot_task')").fetchone()
        if not row:
            return
        state = json.loads(row[0])
        if (state.get('sheet_wrapper_request') and not store._inference_pending(db)
                and (state['status'] in SETTLED
                     or state['status'] == 'PAUSED' and state['stop_requested'] and state['reason'] == STALE_SOURCE
                     or clean_shutdown and state['status'] == 'PAUSED' and state['reason'] in CLEAN_STOP
                     and not state.get('stop_requested'))
                and not db.execute('SELECT 1 FROM receipts WHERE task=? AND result IS NULL LIMIT 1', (state['id'],)).fetchone()):
            store._pause_pilot(db, 'Settled sheet wrapper pilot completed its bounded assignment.')
            store._bump_control_generation(db)


def resumable(state, row):
    """A clean service stop may resume the same task in its original admitted workflow."""
    return (os.environ.get(WORKFLOW_SCOPE_ENV) == ORDINARY_SCOPE
            and state['status'] == 'PAUSED' and state['reason'] in CLEAN_STOP
            and not state['stop_requested'] and state['activated_at'] is not None
            and bool(state.get('sheet_wrapper_request'))
            and all(row.get(key) == value for key, value in state['sheet_wrapper_request'].items()))


def automatic_start_allowed(db, state, row):
    request = state.get('sheet_wrapper_request')
    if not request or not all(row.get(k) == v for k, v in request.items()):
        return False
    owner = registered(db, row)
    return bool(owner and owner['id'] == state['id'] and (unused(state) or resumable(state, row)))


def catch_up(coordinator, project, *, reader=None, source=None):
    if reader is None:
        from sheet_wrapper_rows import read_wrapper_requests as reader
    if source is None:
        from sheet_wrapper_baseline import sheet_wrapper_source as source
    store = coordinator.store
    with store.connect() as db:
        if not enabled(db):
            return {'state': 'SHEET_WRAPPER_PICKUP_PAUSED'}
    release_finished_slot(store)
    if (coordinator.stop.is_set() or store.queue_enabled() or store.campaign_enabled() or store.autopilot_enabled()
            or store.pilot_task() or store.unresolved_inferences()):
        return {'state': 'SHEET_WRAPPER_LANE_HELD'}

    def already_handled(row):
        with store.connect() as db:
            state = registered(db, row)
            return bool(state and not (unused(state) or resumable(state, row))) or prior_engineering_attempt(db, row)

    rows = reader(already_handled=already_handled)
    if not rows:
        return {'state': 'SHEET_WRAPPER_WAITING'}
    # A temporarily unavailable test/source for one marker cannot starve an
    # independent marked company. The cursor never authorizes a task.
    with store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        last = db.execute("SELECT value FROM settings WHERE key='sheet_wrapper_cursor'").fetchone()
        after = json.loads(last[0]) if last else ''
        ordered = sorted(rows, key=registry_key)
        row = next((candidate for candidate in ordered if registry_key(candidate) > after), ordered[0])
        db.execute("INSERT OR REPLACE INTO settings VALUES ('sheet_wrapper_cursor',?)",
                   (json.dumps(registry_key(row)),))
    if legacy_tennant(row):
        from sheet_tennant_provider import fixture_scope
        if not fixture_scope(row):
            return {'state': 'SHEET_WRAPPER_PROVIDER_UNQUALIFIED'}
    identity = integration(row)
    classic = classic_assignment(row)
    modern = modern_assignment(row)
    source_options = {'modern': modern} if modern is not None else {'classic': classic} if classic is not None else {}
    with source(project, store.base, tests=identity['tests'], **source_options) as baseline:
        batch = BATCH_SOURCE_OVERRIDE.set(baseline)
        workspace = coding_tools.WORKSPACE.set(baseline)
        try:
            state = create_or_read(coordinator, row, identity)
            if not state or not (unused(state) or resumable(state, row)):
                return {'state': 'SHEET_WRAPPER_ALREADY_HANDLED'}
            if (row['company_id'] == 'COMP-0742' and os.environ.get(WORKFLOW_SCOPE_ENV) != ORDINARY_SCOPE
                    and 'tests/test_congatec_ordinary.py' not in state['tests']):
                return {'state': 'SHEET_WRAPPER_REGRESSION_MISSING'}
            if (legacy_tennant(row) or scoped_vicor(row) or classic is not None or modern is not None) and (
                    state['integration'] != identity or state['integration_identity'] != canonical_identity(identity)
                    or state['edit_scope']['paths'] != identity['source_targets']):
                return {'state': 'SHEET_WRAPPER_REGRESSION_MISSING'}
            exact = reader(already_handled=lambda candidate: registry_key(candidate) != registry_key(row))
            if row not in exact:
                return {'state': 'SHEET_WRAPPER_SIGNAL_WITHDRAWN'}
            with coordinator.control_lock:
                if coordinator.stop.is_set():
                    return {'state': 'SHEET_WRAPPER_PICKUP_PAUSED'}
                automatic = AUTOMATIC_START.set(row)
                try:
                    result = coordinator.command({'action': 'pilot-start', 'id': state['id']})
                finally:
                    AUTOMATIC_START.reset(automatic)
            return {'state': 'SHEET_WRAPPER_PILOT_QUEUED', 'company_id': row['company_id'],
                    'cycle_id': row['cycle_id'], 'task_id': result['state']['id']}
        finally:
            coding_tools.WORKSPACE.reset(workspace)
            BATCH_SOURCE_OVERRIDE.reset(batch)
