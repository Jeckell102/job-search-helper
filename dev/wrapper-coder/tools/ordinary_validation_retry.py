"""Classify independent observations and preserve the exact failed candidate."""
import errno
import json
import socket
import time
from urllib.error import HTTPError, URLError

from job_search_helper.ats import FetchError
from job_search_helper.integration_release import digest, source_tree_digest


# These witnesses compare the candidate output to full public jobs following a
# fresh independent source read. Source/access/approval errors do not qualify.
OUTPUT_MISMATCH = {
    'Candidate omitted or changed a public job or full description.',
    'Classic candidate output differs from public inventory.',
    'Modern candidate output differs from complete canonical public descriptions.',
    'Krones candidate output differs from public full descriptions.',
}


def transient(exc):
    if isinstance(exc, FetchError):
        return exc.status == 'failed' and exc.reason == 'Careers page network/timeout failure; board discovery did not complete.'
    if isinstance(exc, HTTPError):
        return exc.code in (408, 425, 429, 500, 502, 503, 504)
    cause = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(cause, TimeoutError):
        return True
    if isinstance(cause, OSError):
        return cause.errno in (errno.ECONNRESET, errno.ECONNREFUSED, errno.ETIMEDOUT,
                               errno.ENETUNREACH, errno.EHOSTUNREACH, socket.EAI_AGAIN)
    return False


class CandidateMismatch(ValueError):
    def __init__(self, message, manifest, request):
        super().__init__(message)
        self.proof = {'request_sha256': digest(request), 'release_id': manifest['release_id'],
                      'source_sha256': manifest['source_manifest_sha256'], 'manifest_sha256': digest(manifest)}


def record_defect(coordinator, folder, task_id, request, result):
    """An offline pass with a measured public mismatch becomes a corrective engineering input."""
    from sheet_wrapper_pickup import enabled, registered

    proof = result.get('candidate_mismatch', {})
    if (result.get('reason') not in OUTPUT_MISMATCH or proof.get('request_sha256') != digest(request)
            or proof.get('source_sha256') != source_tree_digest(folder / 'candidate')):
        raise ValueError('Public defect does not identify the frozen candidate.')
    store = coordinator.store
    with coordinator.control_lock, store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        task = registered(db, request)
        if (coordinator.stop.is_set() or not enabled(db) or not task or task['id'] != task_id
                or task.get('sheet_wrapper_request') != request or task.get('stop_requested')
                or task.get('status') != 'AWAITING_LIVE_VALIDATION' or store._inference_pending(db)
                or db.execute('SELECT 1 FROM receipts WHERE task=? AND result IS NULL', (task_id,)).fetchone()):
            return False
        store._require_current_repair_revision(task)
        reason = result['reason']
        task.update(status='PAUSED_TEST_FAILURE', reason=reason,
                    public_validation_failure=dict(proof, reason=reason, observed_at=time.time()),
                    checkpoint=dict(summary=reason, next_action='Correct the observed output mismatch and rerun independent validation.',
                                    outcome='continue'))
        db.execute('UPDATE tasks SET state=? WHERE id=?', (json.dumps(task), task_id))
    return True
