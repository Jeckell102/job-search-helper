"""Resolve independent engineering requests and historical ordinary scrape scopes."""
from pathlib import Path
import time

from job_search_helper import workflow_repair as repair


def sealed_requests(database):
    """Read immutable work identities. The current company and release are checked at use."""
    root = Path(database).resolve(strict=True).parent / 'scrape-first-pass'
    requests = {}
    for path in sorted(root.glob('run-*/repair-scope.json')):
        folder = path.parent
        if folder.is_symlink() or not repair.WORKFLOW_ID.fullmatch(folder.name):
            continue
        state = repair._read_object(folder / 'workflow.json', private=True)
        if not state or state.get('repair_mode') != repair.ORDINARY_REPAIR_MODE:
            continue
        if state.get('workflow_id') != folder.name:
            raise ValueError('Saved ordinary repair scope belongs to another workflow.')
        window = repair._window(state)
        scope = repair._load_scope(folder, window)
        if scope is None:
            continue
        closed = repair._read_object(folder / 'repair-closed.json', private=True)
        rows = repair._closed_repairs(folder, window, closed) if closed is not None else ()
        confirmed = {row['company_id'] for row in rows if row['state'] == 'confirmed'}
        for request in scope['requests']:
            key = tuple(sorted(request.items()))
            requests[key] = (request, request['company_id'] in confirmed or
                             requests.get(key, (None, False))[1])
    return tuple(request for request, confirmed in requests.values() if not confirmed)


def window_open(database):
    """A busy/empty current window retains priority before its cutoff."""
    folder, state = repair._latest(Path(database))
    if not state or state.get('stage') != 'REPAIRING':
        return False
    window = repair._window(state)
    return time.time() < window['deadline'] and not (folder / 'repair-closed.json').exists()


def engineering_requests(database):
    """Return current typed failures, including producer checkpoints preceding any workflow seal."""
    import sqlite3
    from contextlib import closing

    from job_search_helper import cli
    from job_search_helper.engine import State
    from job_search_helper.ordinary_wrapper_queue import FIELDS, install, present, record
    from job_search_helper.runner import _load_environment
    from sheet_wrapper_rows import _local_candidates

    _load_environment()
    if cli.storage_backend() != 'sqlite':
        return ()
    observations = {}
    missing = []
    with closing(cli.get_repository(write=False)) as local, closing(State(database, readonly=True)) as state:
        rows = _local_candidates(local, state, observations=observations, engineering=True)
        requests = tuple({key: row[key] for key in FIELDS} for row in rows.values())
        indexed = state.connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='ordinary_wrapper_requests'"
        ).fetchone()
        for request in requests:
            stamp = observations[request['company_id']]
            if not indexed or not present(state.connection, request, stamp):
                missing.append((request, stamp))

    if missing:
        # Older releases persisted the same immutable evidence inside their cycle checkpoints.
        # Import it once. Recheck the stamp under the writer lock in case the producer advanced.
        import json
        with closing(sqlite3.connect(database, timeout=5)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            install(db)
            for request, stamp in missing:
                checkpoint = db.execute('SELECT data FROM cycles WHERE id=?', (request['cycle_id'],)).fetchone()
                item = json.loads(checkpoint[0]).get('companies', {}).get(request['company_id'], {}) if checkpoint else {}
                if item.get('wrapper_observation_sha256') == stamp:
                    record(db, request, stamp)
            requests = tuple(request for request in requests if present(db, request, observations[request['company_id']]))
    return requests


def current_request(database, request):
    return request in engineering_requests(database)
