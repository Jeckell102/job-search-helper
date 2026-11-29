"""Follow offline-tested repairs through independent verification and release."""
import json
import time
from contextlib import nullcontext
from uuid import uuid4
import ordinary_validation_lane as validation
from pathlib import Path
from tempfile import TemporaryDirectory

from job_search_helper.integration_release import _read_json, _write_json, digest, source_tree_digest
from job_search_helper.ats import FetchError
from ordinary_validation_retry import CandidateMismatch, OUTPUT_MISMATCH, record_defect, transient
from sheet_provider_profile import VICOR
from sheet_wrapper_auto_qualification import group_allows_request, matches_pilot, qualify_pilot
from sheet_wrapper_pickup import catch_up as pickup, enabled, registry_key, release_finished_slot


RESET = '<urlopen error [Errno 104] Connection reset by peer>'
TRANSPORT_RETRY = 'public-validation-transport-retry'


def waiting_tasks(store):
    """Select only tasks registered by spreadsheet intake with a settled offline pass."""
    with store.connect() as db:
        rows = db.execute("""SELECT t.id,t.state FROM settings s JOIN tasks t
                  ON t.id=json_extract(s.value,'$') WHERE s.key GLOB 'ordinary_wrapper_request:*'
                  AND json_extract(t.state,'$.status')='AWAITING_LIVE_VALIDATION'
                  AND COALESCE(json_extract(t.state,'$.stop_requested'),0)=0
                  ORDER BY t.id""")
        return [(task_id, json.loads(raw)['sheet_wrapper_request']) for task_id, raw in rows]


def current_row(request):
    from sheet_wrapper_rows import read_wrapper_requests
    only = registry_key(request)
    rows = read_wrapper_requests(already_handled=lambda row: registry_key(row) != only)
    return next((row for row in rows if all(row.get(k) == v for k, v in request.items())), None)


def qualify(coordinator, project, folder, task_id, request, row, *, pilot_request=None,
            reuse_frozen=False, ordinary=False):
    from sheet_provider_profile import qualified_paths, qualify_ordinary
    from sheet_wrapper_candidate import read_candidate
    from sheet_wrapper_freeze import freeze_candidate
    from sheet_wrapper_release import read_origin

    cycle, company = read_origin(request['cycle_id'], request['company_id'])
    candidate = read_candidate(coordinator.store, row, qualified_paths=qualified_paths(company, request))
    if candidate is None or candidate['task_id'] != task_id:
        raise ValueError('The ordinary wrapper has no current verified edit.')
    root = folder / 'candidate'
    if reuse_frozen:
        archive = folder / (f'{TRANSPORT_RETRY}-{reuse_frozen}' if ordinary else TRANSPORT_RETRY)
        with TemporaryDirectory(dir=archive, prefix='.measure-') as scratch:
            manifest = freeze_candidate(project, Path(scratch) / 'candidate', candidate, cycle, company)
        if root.is_symlink() or source_tree_digest(root) != manifest['source_manifest_sha256']:
            raise ValueError('Held Vicor package no longer matches the exact tested source.')
        _write_json(archive / 'candidate-binding.json', {
            'manifest_sha256': digest(manifest), 'source_manifest_sha256': manifest['source_manifest_sha256'],
            'candidate_validation_sha256': manifest['validation_receipt_sha256'],
        })
    else:
        manifest = freeze_candidate(project, root, candidate, cycle, company)
    from ordinary_public_feedback import supplemental
    supplemental_report = supplemental(coordinator.store, task_id, candidate, folder / 'candidate', manifest)
    report = None
    try:
        if not supplemental_report:
            report = qualify_pilot(project, folder / 'candidate', manifest, request, pilot_request=pilot_request)
        if report is None:
            if reuse_frozen or ordinary:
                raise ValueError('This qualification lost its independent automatic approval scope.')
            report = qualify_ordinary(folder / 'candidate', manifest, company, request,
                                     python=project / '.venv/bin/python',
                                     runner=Path(__file__).with_name('sheet_breezy_dispatch.py'))
    except ValueError as exc:
        if ordinary and str(exc) in OUTPUT_MISMATCH and source_tree_digest(root) == manifest['source_manifest_sha256']:
            raise CandidateMismatch(str(exc), manifest, request) from exc
        raise
    if report['manifest_sha256'] != digest(manifest) or request != candidate['request']:
        raise ValueError('Qualification does not identify the frozen candidate.')
    if supplemental_report:
        report = dict(report, supplemental_regression=supplemental_report)
    with validation.commit_fence():
        _write_json(folder / 'manifest.json', manifest)
        _write_json(folder / 'public-validation.json', report)
    return {'state': 'LIVE_QUALIFIED', 'release_id': manifest['release_id'],
            'manifest_sha256': digest(manifest), 'capture_sha256': digest(report)}


def _restore_check(folder, task_id, request):
    """Recover finished public evidence; an interrupted observation stops at its saved task."""
    from job_search_helper.integration_release import canonical_manifest
    manifest_file = folder / 'manifest.json'
    report_file = folder / 'public-validation.json'
    scope = {'task_id': task_id, 'company_id': request['company_id']}
    if manifest_file.is_file() and report_file.is_file():
        manifest = canonical_manifest(_read_json(manifest_file))
        report = _read_json(report_file)
        if (manifest['company_id'] == request['company_id'] and manifest['source_revision'] == request['source_revision']
                and report['manifest_sha256'] == digest(manifest) and report['ordinary_request_sha256'] == digest(request)):
            return dict(scope, state='LIVE_QUALIFIED', release_id=manifest['release_id'],
                        manifest_sha256=digest(manifest), capture_sha256=digest(report))
    return dict(scope, state='PUBLIC_VALIDATION_HELD', reason='Public validation was interrupted before a complete report.')


def _idle(coordinator, db):
    store = coordinator.store
    if validation.ACTIVE.get():
        ctl, request, _, current = validation.ACTIVE.get()
        return ctl is coordinator and validation.target(ctl, db, current['task_id'], request) == current['source_sha256']
    return (not coordinator.stop.is_set() and enabled(db) and not store.pilot_task()
            and not store.queue_enabled() and not store.campaign_enabled() and not store.autopilot_enabled()
            and not store.unresolved_inferences())


def _check_public(coordinator, project, folder, task_id, request, row, *, pilot_request,
                  reuse_frozen=False, ordinary=False):
    from ordinary_public_feedback import regression

    try:
        result = qualify(coordinator, project, folder, task_id, request, row, pilot_request=pilot_request,
                         reuse_frozen=reuse_frozen, ordinary=ordinary)
    except CandidateMismatch as exc:
        result = {'state': 'PUBLIC_VALIDATION_HELD', 'reason': str(exc), 'candidate_mismatch': exc.proof}
    except regression.FrozenRegressionFailure:
        result = {'state': 'PUBLIC_VALIDATION_HELD', 'reason': 'Frozen regression failed.'}
    except (FetchError, ValueError, OSError, RuntimeError) as exc:
        result = {'state': 'PUBLIC_VALIDATION_HELD', 'reason': str(exc)[:240]}
        if ordinary and transient(exc):
            attempt = int(reuse_frozen) if type(reuse_frozen) is int else 0
            result.update(transport_retryable=True, validation_attempt=attempt,
                          retry_after=time.time() + min(3600, 60 * 2 ** min(attempt, 6)))
    result.update(task_id=task_id, company_id=request['company_id'])
    with validation.commit_fence():
        _write_json(folder / 'status.json', result)
    return result


def _retry_reset(coordinator, project, folder, task_id, request, previous, *, pilot_request, ordinary=False):
    archive = folder / TRANSPORT_RETRY
    hold = {'state': 'PUBLIC_VALIDATION_HELD', 'task_id': task_id, 'company_id': VICOR, 'reason': RESET}
    if ordinary:
        attempt = previous.get('validation_attempt', 0) + 1
        archive = folder / f'{TRANSPORT_RETRY}-{attempt}'
        if previous.get('retry_after', 0) > time.time():
            return None
        eligible = (request == pilot_request and previous.get('state') == 'PUBLIC_VALIDATION_HELD'
                    and previous.get('task_id') == task_id and previous.get('company_id') == request['company_id']
                    and previous.get('transport_retryable') is True)
    else:
        eligible = (request.get('company_id') == VICOR and previous == hold
                    and matches_pilot(request, pilot_request) and group_allows_request(project, request))
    if (not eligible or folder.is_symlink() or archive.exists() or not (folder / 'candidate').is_dir()
            or any((folder / name).exists() for name in ('manifest.json', 'public-validation.json'))):
        return None
    row = current_row(request)
    if row is None:
        return None
    with coordinator.control_lock, coordinator.store.connect() as db:
        if not _idle(coordinator, db):
            return {'state': 'SHEET_WRAPPER_LANE_HELD'}
        status = folder / 'status.json'
        if _read_json(status) != previous:
            return None
        try:
            archive.mkdir(mode=0o700)
        except FileExistsError:
            return None
        # This exclusive reservation is consumed even if the host exits before a new report.
        _write_json(archive / 'interrupted-hold.json', {'hold': previous, 'request_sha256': digest(request)})
        _write_json(status, {'state': 'CHECKING_PUBLIC_SOURCE', 'task_id': task_id})
    return _check_public(coordinator, project, folder, task_id, request, row, pilot_request=pilot_request,
                         reuse_frozen=attempt if ordinary else True, ordinary=ordinary)


def catch_up(coordinator, project, *, pilot_request=None):
    if pilot_request is None:
        intake = pickup(coordinator, project)
    else:
        from sheet_wrapper_rows import read_wrapper_requests

        def pilot_reader(*, already_handled):
            return read_wrapper_requests(already_handled=lambda row: (
                not matches_pilot(row, pilot_request) or already_handled(row)))

        intake = pickup(coordinator, project, reader=pilot_reader)
    if intake.get('state') != 'SHEET_WRAPPER_WAITING':
        return intake
    return _check_waiting(coordinator, project, pilot_request=pilot_request) or intake


def catch_up_between_scrapes(coordinator, project, database):
    from between_scrape_repairs import sealed_requests
    return catch_up_ordinary(coordinator, project, sealed_requests(database))


def catch_up_ordinary(coordinator, project, requests, *, lane='combined'):
    """Drain the exact workflow's existing drafts before taking another source baseline."""
    from sheet_wrapper_rows import read_workflow_requests
    if lane == 'engineering':
        from sheet_wrapper_rows import read_engineering_requests as read_workflow_requests

    with coordinator.store.connect() as db:
        if not enabled(db) or coordinator.stop.is_set():
            return {'state': 'SHEET_WRAPPER_PICKUP_PAUSED'}
    release_finished_slot(coordinator.store, clean_shutdown=True)
    with coordinator.store.connect() as db:
        if not _idle(coordinator, db):
            return {'state': 'SHEET_WRAPPER_LANE_HELD'}
    admitted = list(requests)
    if lane == 'engineering':
        # Installed retries may own a newer company marker. Only the release
        # path may continue the original identity, using its exact install proof.
        from ordinary_public_feedback import release_folder
        for task_id, request in waiting_tasks(coordinator.store):
            if request not in admitted:
                path = release_folder(coordinator.store, task_id) / 'status.json'
                if path.exists() and _read_json(path).get('state') == 'LIVE_QUALIFIED':
                    admitted.append(request)
    outcome = _check_waiting(coordinator, project, ordinary_requests=admitted, lane=lane) if admitted else None
    if outcome is not None and outcome.get('state') not in {'WORKFLOW_WRAPPER_WAITING_FOR_RELEASE', 'WORKFLOW_WRAPPER_RECHECK_PENDING'}:
        return outcome
    intake = pickup(coordinator, project, reader=lambda *, already_handled: read_workflow_requests(
        requests, already_handled=already_handled))
    return outcome if outcome and intake.get('state') == 'SHEET_WRAPPER_WAITING' else intake


def _hold_waiting(coordinator, folder, task_id, request, state, reason):
    with coordinator.control_lock, coordinator.store.connect() as db:
        if not _idle(coordinator, db):
            return {'state': 'SHEET_WRAPPER_LANE_HELD'}
        folder.mkdir(mode=0o700, exist_ok=True)
        if folder.is_symlink() or (folder / 'status.json').exists():
            return {'state': 'WORKFLOW_WRAPPER_EVIDENCE_CHANGED'}
        held = {'state': state, 'task_id': task_id, 'company_id': request['company_id'], 'reason': reason}
        with validation.commit_fence():
            _write_json(folder / 'status.json', held)
    return held


def _check_waiting(coordinator, project, *, pilot_request=None, ordinary_requests=None, lane='combined'):
    pending = None
    for task_id, request in waiting_tasks(coordinator.store):
        if ordinary_requests is not None and request not in ordinary_requests:
            continue
        if ordinary_requests is None and pilot_request is not None and not matches_pilot(request, pilot_request):
            continue
        task_folder = coordinator.store.base / task_id
        retry = task_folder / ('ordinary-validation-retry.json' if lane == 'validation' else 'ordinary-supervision-retry.json')
        lock = (validation.claim(coordinator, task_id, request) if lane == 'validation' else
                validation.try_lock(task_folder / 'ordinary-validation-claim.lock') if lane == 'engineering'
                else nullcontext(True))
        if ordinary_requests is not None and retry.exists():
            prior = _read_json(retry)
            if prior.get('request_sha256') == digest(request) and prior.get('retry_after', 0) > time.time():
                pending = dict(prior, state='WORKFLOW_WRAPPER_RECHECK_PENDING')
                continue
        try:
            if lane == 'validation':
                from ordinary_public_feedback import release_folder
                folder = release_folder(coordinator.store, task_id)
                p = folder / 'status.json'
                previous = _read_json(p) if p.exists() else {}
                stage = previous.get('state')
                if (stage not in {None, 'CHECKING_PUBLIC_SOURCE', 'VALIDATOR_UNAVAILABLE', 'PUBLIC_VALIDATION_HELD'}
                        or stage == 'PUBLIC_VALIDATION_HELD' and not previous.get('transport_retryable')):
                    continue
            with lock as acquired:
                if not acquired:
                    continue
                result = _check_task(coordinator, Path(project), task_id, request,
                                     pilot_request=pilot_request, ordinary=ordinary_requests is not None, lane=lane)
        except validation.ChangedClaim:
            continue
        except Exception as exc:
            if ordinary_requests is None:
                raise
            # Keep this task's qualification, origin and publication evidence.
            # A failed connector or broken historical receipt cannot claim a
            # different company's turn on the next supervision tick.
            pending = dict(state='WORKFLOW_WRAPPER_RECHECK_PENDING', task_id=task_id,
                           request_sha256=digest(request), reason=str(exc)[:240], retry_after=time.time() + 300)
            _write_json(retry, pending)
            continue
        if retry.exists():
            retry.unlink()
        if result is not None:
            if result.get('state') == 'WORKFLOW_WRAPPER_WAITING_FOR_RELEASE':
                pending = result
            else:
                return result
    return pending


def _check_task(coordinator, project, task_id, request, *, pilot_request, ordinary, lane='combined'):
    store = coordinator.store
    selected = request if ordinary else pilot_request
    from ordinary_public_feedback import feedback_hold, recover_held, release_folder
    folder = release_folder(store, task_id)
    status = folder / 'status.json'
    previous = _read_json(status) if status.exists() else {}
    if lane == 'validation' and previous.get('state') not in (
            None, 'CHECKING_PUBLIC_SOURCE', 'VALIDATOR_UNAVAILABLE', 'PUBLIC_VALIDATION_HELD'):
        return None
    if lane == 'validation' and previous.get('state') == 'PUBLIC_VALIDATION_HELD' and not previous.get('transport_retryable'):
        return None
    if ordinary:
        from stale_wrapper_candidate import recover
        if lane != 'validation':
            refreshed = recover(coordinator, project, task_id, request, folder, previous)
            if refreshed is not None:
                return refreshed
        if (lane == 'engineering' and previous.get('state') != 'LIVE_QUALIFIED'
                and not previous.get('candidate_mismatch') and not feedback_hold(task_id, request, folder, previous)):
            return None
        if previous.get('state') == 'VALIDATOR_UNAVAILABLE':
            from sheet_wrapper_auto_qualification import provider_allows_request
            from sheet_wrapper_rows import read_workflow_requests

            if not provider_allows_request(project, request) or not read_workflow_requests((request,)):
                return None
            row = current_row(request)
            if row is None or (folder / 'candidate').exists():
                return None
            with coordinator.control_lock, store.connect() as db:
                if not _idle(coordinator, db) or _read_json(status) != previous:
                    return {'state': 'SHEET_WRAPPER_LANE_HELD'}
                _write_json(status, {'state': 'CHECKING_PUBLIC_SOURCE', 'task_id': task_id})
            return _check_public(coordinator, project, folder, task_id, request, row,
                                 pilot_request=selected, ordinary=True)
        if previous.get('candidate_mismatch'):
            if current_row(request) is not None and record_defect(coordinator, folder, task_id, request, previous):
                return dict(previous, state='ENGINEERING_CORRECTION_NEEDED')
            return None
        if (previous.get('state') in {'VALIDATOR_UNAVAILABLE', 'CONFIRMED', 'RETRY_INVENTORY_HELD',
                                     'RETRY_PUBLICATION_HELD', 'STALE_COMPANY_REVISION'}
                or str(previous.get('state', '')).startswith('HELD_')
                or previous.get('state') == 'PUBLIC_VALIDATION_HELD'
                and previous.get('transport_retryable') is not True and not feedback_hold(task_id, request, folder, previous)):
            return None
    if folder.exists():
        if previous.get('state') in (None, 'CHECKING_PUBLIC_SOURCE'):
            previous = _restore_check(folder, task_id, request)
            if lane == 'validation' and previous['state'] != 'LIVE_QUALIFIED':
                # A prior process may have been stopped mid-freeze or during
                # the witness. Preserve all evidence before rechecking.
                observation = folder / 'validation-observation.json'
                if observation.exists():
                    from sheet_wrapper_auto_qualification import read_pilot_approval
                    saved = _read_json(observation)
                    approval = read_pilot_approval(project, saved['manifest'], saved['report'], request, pilot_request=request)
                    if approval:
                        with validation.commit_fence():
                            _write_json(folder / 'manifest.json', saved['manifest'])
                            _write_json(folder / 'public-validation.json', saved['report'])
                        previous = _restore_check(folder, task_id, request)
                if previous['state'] != 'LIVE_QUALIFIED':
                    with validation.commit_fence():
                        folder.rename(folder.with_name('interrupted-' + folder.name + '-' + uuid4().hex))
                    return {'state': 'ORDINARY_VALIDATION_REQUEUED', 'task_id': task_id}
            with validation.commit_fence():
                _write_json(status, previous)
            if lane == 'validation':
                return previous
        if ordinary and previous.get('transport_retryable') is True:
            from sheet_wrapper_auto_qualification import provider_allows_request

            if not provider_allows_request(project, request):
                return None
        retried = _retry_reset(coordinator, project, folder, task_id, request, previous,
                               pilot_request=selected, ordinary=ordinary)
        if retried is not None:
            return retried
        if feedback_hold(task_id, request, folder, previous):
            generation = store.control_generation()
            state = store.get(task_id)
            row = current_row(request)
            if row is None:
                return None
            try:
                result = recover_held(coordinator, project, folder, state, row, generation)
            except (ValueError, OSError, RuntimeError) as exc:
                previous = dict(previous, feedback_checked=True, feedback_reason=str(exc)[:240])
            else:
                if result and result['state'] == 'SHEET_WRAPPER_LANE_HELD':
                    return result
                previous = dict(previous, feedback_checked=True, correction=result)
            _write_json(status,previous)
            return result if previous.get('correction') else previous
        if previous.get('state') == 'LIVE_QUALIFIED' and lane != 'validation':
            from sheet_wrapper_activation import continue_if_admitted
            if ordinary and previous.get('activation_retry_after', 0) > time.time():
                result = None
            else:
                try:
                    result = continue_if_admitted(coordinator, project, folder, task_id, request, previous,
                                                  pilot_request=selected)
                except (KeyError, OSError, RuntimeError, ValueError) as exc:
                    if not ordinary:
                        raise
                    # The qualified manifest stays sealed. Retry this task's
                    # readback separately and keep working other candidates.
                    previous = dict(previous, activation_error=str(exc)[:240],
                                    activation_retry_after=time.time() + 300)
                    _write_json(status, previous)
                    result = None
            if result is not None:
                stage = result.get('state', '')
                waiting = (stage.startswith('WAITING') or stage.endswith('_PENDING')
                           or stage in {'STATUS_SNAPSHOT_BUSY', 'SAVED_SYNC_PENDING',
                                        'AWAITING_INVENTORY', 'INVENTORY_SAVED'})
                if not ordinary or not waiting:
                    return result
        if ordinary and previous.get('state') == 'LIVE_QUALIFIED':
            pending = {'state': 'WORKFLOW_WRAPPER_WAITING_FOR_RELEASE', 'task_id': task_id}
            if previous.get('activation_error'):
                pending['reason'] = previous['activation_error']
            return pending
        if not ordinary and previous.get('state') != 'CONFIRMED':
            return previous
        return None
    if ordinary:
        from sheet_wrapper_auto_qualification import provider_allows_request
        from sheet_wrapper_rows import read_workflow_requests

        if not read_workflow_requests((request,)):
            return _hold_waiting(coordinator, folder, task_id, request, 'PUBLIC_VALIDATION_HELD',
                                 'The recorded failure no longer matches the current local company source.')
        if not provider_allows_request(project, request):
            return _hold_waiting(coordinator, folder, task_id, request, 'VALIDATOR_UNAVAILABLE',
                                 'A tested wrapper was saved. No reviewed independent verifier covers this source.')
    row = current_row(request)
    if row is None:
        if ordinary:
            return _hold_waiting(coordinator, folder, task_id, request, 'PUBLIC_VALIDATION_HELD',
                                 'The live Companies row does not confirm the recorded failure and source.')
        return None
    with coordinator.control_lock, store.connect() as db:
        if not _idle(coordinator, db):
            return {'state': 'SHEET_WRAPPER_LANE_HELD'}
        folder.mkdir(mode=0o700)
        _write_json(status, {'state': 'CHECKING_PUBLIC_SOURCE', 'task_id': task_id})
    return _check_public(coordinator, project, folder, task_id, request, row, pilot_request=selected,
                         ordinary=ordinary)
