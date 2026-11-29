"""Recover ordinary wrapper work from sealed scrape scopes after the wait ends."""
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


def current_request(database, request):
    from sheet_wrapper_rows import read_workflow_requests

    return request in sealed_requests(database) and bool(read_workflow_requests((request,)))
