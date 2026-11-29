"""Continue only the ordinary release selected by an independently pinned approval."""
from contextlib import closing
from hashlib import sha256
import os

from amphenol_retry_completion import RetryReleaseApproval
from job_search_helper import cli, private_file_custody as custody
from job_search_helper.integration_release import _read_json, _write_json, canonical_manifest, digest
from job_search_helper.company_events import current_company_source_revision
from job_search_helper.integration_release import assert_release_settled, release_binding
from job_search_helper.qualified_release_owner import (
    UnfinishedScrapeWork, continue_scheduled_qualified, read_active_retry_binding,
)
from job_search_helper.release_controller import _retry_binding
from job_search_helper.repair_retry import (
    RepairRetryBridge, canonical_retry_binding, retry_request, shares_safe_qualified_retry_boundary,
)
from sheet_wrapper_candidate import read_candidate
from sheet_wrapper_completion import acknowledge_completion
from sheet_wrapper_pickup import enabled
from sheet_wrapper_release import read_origin, release_candidate


def _check_evidence(folder, manifest, approval, descriptor, previous, request, task_id=None):
    report = _read_json(folder / 'public-validation.json')
    manifest_sha = digest(manifest)
    if (manifest_sha != previous['manifest_sha256'] or report['manifest_sha256'] != manifest_sha
            or report['ordinary_request_sha256'] != digest(request) or report['company_id'] != request['company_id']
            or digest(report) != previous['capture_sha256']):
        raise ValueError('Stored public validation differs from the selected manifest.')
    if (task_id or previous.get('task_id')) == 'WRAP-a854d9dd32':
        from supplemental_regression import BUNDLE, FIXTURE_HASH, TASK, TEST
        passed = report.get('supplemental_regression', {})
        if (passed.get('passed') != 1 or passed.get('task_id') != TASK or passed.get('test') != TEST
                or passed.get('frozen_bundle_sha256') != BUNDLE or passed.get('fixture_sha256') != FIXTURE_HASH
                or passed.get('manifest_sha256') != manifest_sha or passed.get('request_sha256') != digest(request)
                or passed.get('source_sha256') != manifest['source_manifest_sha256']):
            raise ValueError('This original assignment requires its independent supplemental regression pass.')
    if (task_id or previous.get('task_id')) == 'WRAP-1a1915f623':
        from commscope_supplemental import BUNDLE, FIXTURE_HASH, NODE, REQUEST, TASK, TEST
        passed = report.get('supplemental_regression')
        if (request != REQUEST or not isinstance(passed, dict) or type(passed.get('passed')) is not int
                or passed['passed'] != 1 or passed.get('task_id') != TASK or passed.get('test') != TEST
                or passed.get('node') != NODE or passed.get('frozen_bundle_sha256') != BUNDLE
                or passed.get('fixture_sha256') != FIXTURE_HASH or passed.get('manifest_sha256') != manifest_sha
                or passed.get('request_sha256') != digest(REQUEST)
                or passed.get('source_sha256') != manifest['source_manifest_sha256']):
            raise ValueError('This CommScope assignment requires its independent supplemental regression pass.')
    raw, _, stamp = custody.read_file(descriptor, manifest['release_id'] + '.json', 16384)
    receipt = custody.decode(raw)
    if (sha256(raw).hexdigest() != approval.receipt_sha256
            or receipt['capture_manifest_sha256'] != digest(report)):
        raise ValueError('The independent approval covers a different public observation.')
    custody.named_file(descriptor, manifest['release_id'] + '.json', stamp)


def _revision(cid):
    if cli.storage_backend() != 'sqlite':
        return None
    with closing(cli.get_repository(write=False)) as repo:
        return current_company_source_revision(repo, cid)


def _completed_install(records, manifest, request, task_id):
    path = records / manifest['release_id'] / 'receipt.json'
    if not path.exists():
        return None
    receipt = _read_json(path)
    verification = receipt['verification']
    binding = canonical_retry_binding(_retry_binding(receipt))
    if (receipt.get('state') != 'COMPLETE' or receipt['manifest_sha256'] != digest(manifest)
            or digest(verification) != manifest['validation_receipt_sha256']
            or verification['task_id'] != task_id or verification['request'] != request
            or verification['failed_request_id'] != manifest['failed_request_id']
            or binding['release'] != release_binding(manifest)
            or any(binding[k] != manifest[k] for k in ('failed_request_id', 'company_id', 'source_revision'))):
        raise ValueError('Installed receipt differs from the original qualified spreadsheet repair.')
    return binding


def _advance_installed(coordinator, project, database, manifest, binding, pins):
    attempt = binding['attempt_id']
    intent = database.parent / 'repair-retry' / 'intents' / (attempt + '.json')
    needs_scheduling = not intent.exists()
    if not needs_scheduling:
        report = acknowledge_completion(coordinator, database, cli.job_database_path(), manifest, attempt)
        if report['state'] in {'CONFIRMED', 'OUTCOME_DELIVERY_PENDING',
                               'STATUS_SNAPSHOT_BUSY'} or report['state'].startswith('HELD_'):
            return report
        needs_scheduling = report['state'] == 'WAITING_FOR_QUEUE'
        if needs_scheduling and not shares_safe_qualified_retry_boundary(
                database, retry_request(binding, enqueued_at=binding['activated_at'])):
            return report
    # COMPLETE history may still be read above after a different release.
    # Scheduling or launching is permitted only on the currently active installation.
    current = read_active_retry_binding(database, manifest, **pins)
    if current != binding:
        raise ValueError('Scheduled ordinary attempt differs from the active installation.')
    if needs_scheduling:
        delivered = RepairRetryBridge(database, current_source_revision=_revision).deliver(binding, qualified=True)
        state = delivered['state']
        if state in ('WAITING_SAFE_REQUEST_BOUNDARY', 'STALE_COMPANY_REVISION'):
            return {'state': state, 'attempt_id': attempt}
    else:
        state = 'REQUEST_ALREADY_DURABLE'
    schedule = {k: binding[k] for k in ('attempt_id', 'company_id', 'source_revision', 'failed_request_id')}
    schedule.update(release_id=manifest['release_id'], state=state)
    launched = continue_scheduled_qualified(project, schedule, **pins, database=database)
    worker = launched['retry']
    if worker['state'] == 'COMPLETE':
        return acknowledge_completion(coordinator, database, cli.job_database_path(), manifest, attempt)
    return dict(worker, attempt_id=attempt)


def _approval(project, release_id):
    """Reread the independent release owner's exact pin at each idle boundary."""
    from pathlib import Path
    import re
    if not isinstance(release_id, str) or not re.fullmatch(r'REL-[0-9a-f]{24}', release_id):
        return None
    raw = os.environ.get('WRAPPER_ORDINARY_RELEASE_APPROVAL')
    if raw:
        selected = RetryReleaseApproval.from_json(raw)
        if selected.release_id == release_id:
            return selected
    directory = Path(project) / '.state/ordinary-wrapper-approvals'
    try:
        descriptor = os.open(directory, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    except FileNotFoundError:
        return None
    try:
        if custody.directory(os.fstat(descriptor)) != custody.named_path_identity(directory):
            raise ValueError('Release approval directory changed.')
        name = release_id + '.pin.json'
        try:
            pin, _, stamp = custody.read_file(descriptor, name, 4096)
        except FileNotFoundError:
            return None
        selected = RetryReleaseApproval.from_json(pin.decode())
        custody.named_file(descriptor, name, stamp)
        if selected.release_id != release_id:
            raise ValueError('Release approval does not select the exact manifest.')
        return selected
    finally:
        os.close(descriptor)


def continue_if_admitted(coordinator, project, folder, task_id, request, previous, *, pilot_request=None):
    from sheet_wrapper_auto_qualification import matches_pilot, read_pilot_approval

    if pilot_request is not None and not matches_pilot(request, pilot_request):
        return None
    approval = _approval(project, previous['release_id'])
    if approval is None and pilot_request is None:
        return None
    manifest = canonical_manifest(_read_json(folder / 'manifest.json'))
    if approval is None:
        report = _read_json(folder / 'public-validation.json')
        approval = read_pilot_approval(project, manifest, report, request, pilot_request=pilot_request)
        if approval is None:
            return None
    if (manifest['release_id'] != approval.release_id or manifest['company_id'] != request['company_id']
            or manifest['source_revision'] != request['source_revision']):
        raise ValueError('Ordinary retry release or company differs from its original task.')
    database = cli.state_path()
    records = database.parent / 'integration-releases'
    store = coordinator.store
    with coordinator.control_lock, approval.descriptor() as fd, approval.open() as owner:
        owner.require(manifest)
        _check_evidence(folder, manifest, approval, fd, previous, request, task_id)
        pins = dict(approval_path=approval.directory, approval_fd=fd,
                    owner_identity=(approval.device, approval.inode), approval_sha256=approval.receipt_sha256)
        with store.connect() as db:
            from sheet_wrapper_pickup import registered
            task = registered(db, request)
            if (not task or task['id'] != task_id or task.get('sheet_wrapper_request') != request
                    or task.get('stop_requested') or task.get('status') != 'AWAITING_LIVE_VALIDATION'):
                return None
            if (not enabled(db) or coordinator.stop.is_set() or store.pilot_task()
                    or store.queue_enabled() or store.campaign_enabled() or store.autopilot_enabled()
                    or store.unresolved_inferences()):
                return None
        binding = _completed_install(records, manifest, request, task_id)
        if binding:
            report = _advance_installed(coordinator, project, database, manifest, binding, pins)
        else:
            from sheet_provider_profile import qualified_paths
            from sheet_wrapper_supervision import current_row
            if previous.get('attempt_id'):
                raise ValueError('An already scheduled spreadsheet release lost its install receipt.')
            assert_release_settled(database.parent)
            row = current_row(request)
            if row is None:
                return None
            _, company = read_origin(request['cycle_id'], request['company_id'])
            candidate = read_candidate(store, row, qualified_paths=qualified_paths(company, request))
            if not candidate or candidate['task_id'] != task_id:
                raise ValueError('Current task no longer owns the qualified wrapper.')
            try:
                result = release_candidate(project, folder / 'candidate', database, records, manifest,
                                           candidate=candidate, read_origin=read_origin, **pins)
            except UnfinishedScrapeWork:
                return {'state': 'WAITING_FOR_SCRAPER', 'task_id': task_id}
            attempt = result['release']['attempt_id']
            if result['retry'] and result['retry']['state'] == 'COMPLETE':
                report = acknowledge_completion(coordinator, database, cli.job_database_path(), manifest, attempt)
            else:
                report = dict(result['retry'] or {'state': result['release']['state']}, attempt_id=attempt)
        stage = report['state']
        terminal = (stage == 'CONFIRMED' or stage.startswith('HELD_')
                    or stage in {'STALE_COMPANY_REVISION', 'RETRY_INVENTORY_HELD', 'RETRY_PUBLICATION_HELD'})
        updated = dict(previous, attempt_id=report['attempt_id'], retry_state=stage)
        if terminal:
            updated.update(report)
        if updated != previous:
            _write_json(folder / 'status.json', updated)
        return dict(report, task_id=task_id)
