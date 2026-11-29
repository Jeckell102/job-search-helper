"""Return an offline-tested draft to engineering when its installed baseline advances."""
from difflib import unified_diff
from hashlib import sha256
import json
from pathlib import Path

from coordinator_acceptance import digest
from job_search_helper import integration_release as release


def reference(project, candidate, package_files):
    """Retain the old edit as guidance only where its exact preimage is still installed."""
    changed_paths = {}
    for name, expected in candidate['before'].items():
        info = package_files.get(Path(name).name)
        current_hash = info['sha256'] if info else None
        detail = {'before': expected, 'after': candidate['after'][name]}
        if expected == current_hash:
            original = (project / name).read_bytes() if info else b''
            if not info or sha256(original).hexdigest() == expected:
                revised = candidate['source_bytes'][name].decode().splitlines()
                patch = '\n'.join(unified_diff(original.decode().splitlines(), revised, n=3, lineterm=''))
                if len(patch) <= 4000:
                    detail['reference_diff'] = patch
        changed_paths[name] = detail
    return {'task_id': candidate['task_id'], 'prior_offline_receipt_ids': candidate['verification']['receipt_ids'],
            'prior_candidate_manifest': candidate['verification']['manifest_sha256'], 'paths': changed_paths}


def recoverable_artifacts(project, folder, request, previous):
    if previous.get('state') != 'LIVE_QUALIFIED':
        return not any((folder / name).exists() for name in ('manifest.json', 'public-validation.json', 'candidate'))
    if previous.get('attempt_id') or previous.get('retry_state'):
        return False
    manifest = release.canonical_manifest(release._read_json(folder / 'manifest.json'))
    report = release._read_json(folder / 'public-validation.json')
    record = project / '.state/integration-releases' / manifest['release_id']
    return (not record.exists() and not record.is_symlink()
            and manifest['release_id'] == previous.get('release_id')
            and manifest['company_id'] == request['company_id'] and manifest['source_revision'] == request['source_revision']
            and release.digest(manifest) == previous.get('manifest_sha256') == report.get('manifest_sha256')
            and report.get('company_id') == request['company_id']
            and report.get('ordinary_request_sha256') == release.digest(request)
            and release.digest(report) == previous.get('capture_sha256'))


def recover(coordinator, project, task_id, request, folder, previous):
    from sheet_wrapper_candidate import read_candidate
    from sheet_wrapper_pickup import enabled, registered
    from sheet_wrapper_rows import read_workflow_requests

    allowed = previous.get('state') in ('VALIDATOR_UNAVAILABLE', 'LIVE_QUALIFIED') or (
        previous.get('state') == 'PUBLIC_VALIDATION_HELD'
        and previous.get('reason') == 'The installed package differs from the tested assignment baseline.')
    if previous and (not allowed or previous.get('task_id') != task_id
                     or previous.get('company_id') != request['company_id']):
        return None
    if not recoverable_artifacts(project, folder, request, previous):
        return None
    state = coordinator.store.get(task_id)
    if not state or state.get('status') != 'AWAITING_LIVE_VALIDATION' or state.get('sheet_wrapper_request') != request:
        return None
    journal = release.assert_release_settled(project / '.state')
    if not journal or journal.get('state') != 'COMPLETE':
        return None
    installed = release._tree_metadata(project / 'src/job_search_helper', suffix=('.py', '.json'))
    package_prefix = 'src/job_search_helper/'
    tested = {key[len(package_prefix):]: value for key, value in state['assignment_baseline']['manifest'].items()
              if key.startswith(package_prefix) and key.endswith(('.py', '.json'))}
    current = {key: value['sha256'] for key, value in installed.items()}
    if tested == current or release.digest(installed) != journal['release']['source_manifest_sha256']:
        return None
    rows = read_workflow_requests((request,))
    if len(rows) != 1:
        return None
    row = rows[0]
    # Read the isolated engineering proof against its original assigned paths.
    # Public qualification and installation still use their own provider scopes.
    candidate = read_candidate(coordinator.store, row, qualified_paths={
        row['ats_source'].strip().casefold(): state['edit_scope']['paths']})
    if not candidate or candidate['task_id'] != task_id or candidate['verification']['baseline_package_sha256'] != digest(tested):
        return None
    evidence = reference(project, candidate, installed)
    if previous.get('state') == 'LIVE_QUALIFIED':
        manifest = release.canonical_manifest(release._read_json(folder / 'manifest.json'))
        if manifest['before_source_manifest_sha256'] == journal['release']['source_manifest_sha256']:
            return None
        evidence['prior_qualification'] = {k: previous[k] for k in ('release_id', 'manifest_sha256', 'capture_sha256')}
    evidence['new_release_id'] = journal['release_id']
    evidence['changed_package_files'] = sorted(k for k in set(tested) | set(current) if tested.get(k) != current.get(k))[:40]
    # Fence another process installing this exact qualified release while its engineering owner changes.
    from contextlib import nullcontext
    from job_search_helper.cli import scraper_lock_name, writer_lock
    qualified = previous.get('state') == 'LIVE_QUALIFIED'
    lock = writer_lock(project / '.state' / scraper_lock_name()) if qualified else nullcontext()
    with coordinator.control_lock, lock, coordinator.store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        if (coordinator.stop.is_set() or not enabled(db) or registered(db, request) != state
                or state.get('stop_requested') or coordinator.store._inference_pending(db)
                or db.execute('SELECT 1 FROM receipts WHERE task=? AND result IS NULL', (task_id,)).fetchone()
                or release.assert_release_settled(project / '.state') != journal
                or ((release._read_json(folder / 'status.json') if (folder / 'status.json').exists() else {}) != previous)
                or not recoverable_artifacts(project, folder, request, previous)):
            return None
        coordinator.store._require_current_repair_revision(state)
        reason = 'Installed package advanced after this candidate passed offline verification.'
        state.update(status='PAUSED_ERROR', reason=reason, prior_tested_candidate=evidence,
                     checkpoint={'summary': reason, 'next_action': 'Recreate the scoped edit on the current source and run both tests.',
                                 'outcome': 'continue'})
        db.execute('UPDATE tasks SET state=? WHERE id=?', (json.dumps(state), task_id))
    return {'state': 'UPDATED_BASELINE_REQUIRES_RETEST', 'task_id': task_id, 'release_id': journal['release_id']}
