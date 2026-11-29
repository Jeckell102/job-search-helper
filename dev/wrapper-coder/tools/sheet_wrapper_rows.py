"""Read fresh ordinary-scrape repair requests from the working Companies tab."""

from collections import Counter
import json
from pathlib import Path
import sqlite3
from contextlib import closing

from job_search_helper import cli
from job_search_helper.company_events import canonical_company_fact, source_revision
from job_search_helper.engine import State
from job_search_helper.sheet_profile import profile_schemas
from job_search_helper.wrapper_handoff import CYCLE_ID, _ordinary_failure_request, wrapper_marker, wrapper_request_facts


def _request_for_company(company, state, cycles, local):
    cycle_id = company.get('Active Cycle ID')
    if (not isinstance(cycle_id, str) or not CYCLE_ID.fullmatch(cycle_id)
            or company.get('Next Action') != wrapper_marker(cycle_id)
            or company.get('Claimed By') or company.get('Claim Token')):
        return None
    if cycle_id not in cycles:
        cycles[cycle_id] = state.cycle(cycle_id)
    cycle = cycles[cycle_id]
    if not cycle or cycle.get('id') != cycle_id:
        return None
    facts = wrapper_request_facts(cycle, company)
    if not facts and cycle.get('companies', {}).get(company.get('Company ID'), {}).get('stage') == 'inventory':
        # Reopen only the saved ordinary partial result. The scraper may still
        # have outstanding job publication while its wrapper is built.
        from job_search_helper.ordinary_pending_marker import pending_marker_proof
        path = Path(state.path).resolve().with_name('inventories.sqlite3')
        with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as inbox:
            inbox.execute('BEGIN')
            try:
                facts, _ = pending_marker_proof(local, cycle, company, inbox)
            except ValueError:
                return None
    if not facts or facts['source_revision'] != source_revision(company):
        return None
    fact = canonical_company_fact(company)
    if not fact['eligible']:
        return None
    return {**facts, 'company': company['Company'], 'ats_source': fact['ats_source'],
            'official_careers_url': fact['official_careers_url']}


def _indexed_inflight(company, state, cycles):
    """Read a producer-stamped failure before its local publication plan has finished."""
    from job_search_helper.wrapper_handoff import _matched_observation

    cid, cycle_id = company.get('Company ID'), company.get('Active Cycle ID')
    if (not isinstance(cycle_id, str) or not CYCLE_ID.fullmatch(cycle_id)
            or company.get('Claimed By') or company.get('Claim Token')
            or company.get('Scan State') == 'Blocked / Manual Review'):
        return None
    rows = state.connection.execute("""SELECT observation_sha256,request FROM ordinary_wrapper_requests
        WHERE cycle_id=? AND company_id=?""", (cycle_id, cid)).fetchall()
    if not rows:
        return None
    if cycle_id not in cycles:
        cycles[cycle_id] = state.cycle(cycle_id)
    cycle = cycles[cycle_id]
    item = (cycle or {}).get('companies', {}).get(cid, {})
    if (not cycle or cycle.get('id') != cycle_id or cycle.get('status') != 'In Progress'
            or item.get('stage') not in ('queued', 'inventory')):
        return None
    stamp = item.get('wrapper_observation_sha256')
    matches = [json.loads(raw) for digest, raw in rows if digest == stamp]
    if len(matches) != 1:
        return None
    path = Path(state.path).resolve().with_name('inventories.sqlite3')
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as inbox:
        result = inbox.execute('SELECT payload,blocked FROM inventories WHERE cycle=? AND company=?',
                               (cycle_id, cid)).fetchone()
    if not result or result[1]:
        return None
    facts = _matched_observation(cycle, company, item, json.loads(result[0]))
    identity = canonical_company_fact(company)
    if facts != matches[0] or not identity['eligible']:
        return None
    return {**facts, 'company': company['Company'], 'ats_source': identity['ats_source'],
            'official_careers_url': identity['official_careers_url']}


def _local_candidates(local, state, *, already_handled=None, requests=None, observations=None, engineering=False):
    candidates = {}
    cycles = {}
    rows = local.read('Companies')
    ids = Counter(str(row.get('Company ID', '')).strip().casefold() for row in rows)
    indexed = engineering and state.connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='ordinary_wrapper_requests'"
    ).fetchone()
    for row in rows:
        company_id = str(row.get('Company ID', '')).strip()
        if (not company_id or ids[company_id.casefold()] != 1
                or requests is not None and (company_id, row.get('Active Cycle ID')) not in requests and company_id not in requests):
            continue
        marker = str(row.get('Next Action', '')).startswith('Needs wrapper [')
        request = _indexed_inflight(row, state, cycles) if indexed else None
        if not request and marker:
            request = _request_for_company(row, state, cycles, local)
        if not request:
            continue
        if engineering:
            from job_search_helper.ordinary_wrapper_queue import FIELDS
            if not _ordinary_failure_request({key: request[key] for key in FIELDS}):
                continue
        if requests is not None:
            owner = requests.get((company_id, request['cycle_id']), requests.get(company_id))
            if owner is None or any(request.get(key) != value for key, value in owner.items()):
                continue
        if requests is not None or observations is not None:
            cycle = cycles[request['cycle_id']]
            item = cycle['companies'][company_id]
            from job_search_helper.ats import validate_outcome_failure

            observed = validate_outcome_failure(item.get('outcome_failure'))
            if observed is None:
                continue
            request['observed_failure'] = observed
            if observations is not None:
                observations[company_id] = item['wrapper_observation_sha256']
        if not (already_handled and already_handled(request)):
            candidates[company_id] = request
    return candidates


def pending_sheet_requests(local, state, open_remote, *, already_handled=None):
    """Only a locally recorded failure whose current Sheet row agrees can start legacy intake."""
    candidates = _local_candidates(local, state, already_handled=already_handled)
    if not candidates:
        return []

    # One read on a genuine pending request. The ordinary Companies reader
    # resolves actual URL cells, including Sheets hyperlinks with display text.
    rows = open_remote().read('Companies')
    ids = Counter(str(row.get('Company ID', '')).strip().casefold() for row in rows)
    result = []
    for row in rows:
        company_id = str(row.get('Company ID', '')).strip()
        request = candidates.get(company_id)
        if (request and ids[company_id.casefold()] == 1
                and row.get('Next Action') == wrapper_marker(request['cycle_id'])
                and str(row.get('Company Status', '')).strip().casefold() == 'active'
                and not row.get('Claimed By') and not row.get('Claim Token')
                and row.get('Company') == request['company']
                and source_revision(row) == request['source_revision']):
            result.append(request)
    return result


def read_engineering_requests(requests, *, already_handled=None):
    return _read_requests(requests, already_handled=already_handled, engineering=True)


def read_workflow_requests(requests, *, already_handled=None):
    return _read_requests(requests, already_handled=already_handled, engineering=False)


def _read_requests(requests, *, already_handled, engineering):
    """Resolve only locally sealed failures belonging to the admitted ordinary workflow."""
    from job_search_helper.runner import _load_environment
    if not requests:
        return []
    admitted = {}
    for request in requests:
        key = request['company_id'], request['cycle_id']
        if admitted.setdefault(key, request) != request:
            raise ValueError('Conflicting wrapper request identities for the same company and cycle.')
    _load_environment()
    if cli.storage_backend() != 'sqlite':
        return []
    with closing(cli.get_repository(write=False)) as local, closing(State(cli.state_path(), readonly=True)) as state:
        return list(_local_candidates(local, state, already_handled=already_handled, requests=admitted, engineering=engineering).values())


def read_wrapper_requests(*, already_handled=None):
    from job_search_helper.runner import _load_environment
    _load_environment()
    if cli.storage_backend() != 'sqlite':
        return []
    with closing(cli.get_repository(write=False)) as local, closing(State(cli.state_path(), readonly=True)) as state:
        def open_remote():
            return cli.get_remote_repository(
                write=False, interactive=False, schemas=profile_schemas(local.get_meta('sheets_profile')),
                evidence_archives=False,
            )
        return pending_sheet_requests(local, state, open_remote, already_handled=already_handled)
