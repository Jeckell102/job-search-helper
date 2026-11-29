"""A deterministic check of a settled ordinary draft, independent of model calls."""
from contextlib import contextmanager
from contextvars import ContextVar
import fcntl
import json
import os
import sqlite3
from pathlib import Path
import time
from uuid import uuid4

from job_search_helper.integration_release import _read_json, _write_json, digest

ACTIVE = ContextVar('ordinary_validation_claim', default=None)


class ChangedClaim(Exception):
    """An operator action or source change withdrew the validation task."""


@contextmanager
def try_lock(path, *, shared=False):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'a') as handle:
        try:
            fcntl.flock(handle, (fcntl.LOCK_SH if shared else fcntl.LOCK_EX) | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
        else:
            yield True


def target(coordinator, db, task_id, request):
    from sheet_wrapper_pickup import enabled, registered

    store = coordinator.store
    task = registered(db, request)
    if (coordinator.stop.is_set() or not enabled(db) or not task or task['id'] != task_id
            or task.get('status') != 'AWAITING_LIVE_VALIDATION' or task.get('stop_requested')
            or task.get('inference_session_open')
            or db.execute("SELECT 1 FROM settings WHERE key='pilot_task' AND json_extract(value,'$')=?",
                          (task_id,)).fetchone()
            or task.get('sheet_wrapper_request') != request or store._inference_pending(db, task_id)
            or db.execute('SELECT 1 FROM receipts WHERE task=? AND result IS NULL LIMIT 1', (task_id,)).fetchone()):
        return None
    store._require_disk_capacity(db)
    return digest([task.get('manifest'), task.get('sheet_verification_corrections'), task.get('assignment_baseline')])


@contextmanager
def claim(coordinator, task_id, request):
    path = coordinator.store.base / task_id / 'ordinary-validation-claim.json'
    with try_lock(path.with_suffix('.lock')) as locked:
        if not locked:
            yield False
            return
        with coordinator.store.connect() as db:
            fingerprint = target(coordinator, db, task_id, request)
        if fingerprint is None:
            yield False
            return
        current = dict(task_id=task_id, request_sha256=digest(request), source_sha256=fingerprint,
                       claim_id=uuid4().hex, pid=os.getpid(), started_at=time.time(), state='VALIDATING')
        _write_json(path, current)
        token = ACTIVE.set((coordinator, request, path, current))
        try:
            yield True
        finally:
            ACTIVE.reset(token)
            _write_json(path, dict(current, state='RELEASED', finished_at=time.time()))


@contextmanager
def witness_source_fence():
    """Protect final witness measurements from an ordinary production install."""
    active = ACTIVE.get()
    if active is None:
        yield
        return
    with try_lock(active[0].store.base / 'ordinary-release-source.lock', shared=True) as acquired:
        if not acquired:
            raise ChangedClaim('Production source is changing; retain the observation for a fresh check.')
        yield


@contextmanager
def commit_fence():
    """Fence the seal/result against operator controls from other processes."""
    active = ACTIVE.get()
    if active is None:
        yield
        return
    coordinator, request, path, current = active
    from sheet_wrapper_rows import read_workflow_requests
    if not read_workflow_requests((request,)):
        raise ChangedClaim('Company marker or source changed before validation could commit.')
    with coordinator.store.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        if (_read_json(path) != current
                or target(coordinator, db, current['task_id'], request) != current['source_sha256']):
            raise ChangedClaim('Validation claim withdrawn before publication.')
        yield


def tick(coordinator, project, requests):
    from sheet_wrapper_supervision import _check_waiting

    with try_lock(coordinator.store.base / 'ordinary-validator.lock') as acquired:
        if not acquired:
            return {'state': 'ORDINARY_VALIDATION_BUSY'}
        result = _check_waiting(coordinator, project, ordinary_requests=requests, lane='validation')
        return result or {'state': 'ORDINARY_VALIDATION_WAITING'}


def supervise(coordinator, validate):
    """Native host loop; the companion observes this heartbeat for takeover."""
    while not coordinator.stop.is_set():
        try:
            result = validate(coordinator)
        except Exception as exc:
            result = {'state': 'ORDINARY_VALIDATION_RECHECK', 'reason': str(exc)[:240]}
        try:
            with coordinator.store.connect() as db:
                db.execute("INSERT OR REPLACE INTO settings VALUES ('ordinary_validation_supervision',?)",
                           (json.dumps(dict(ordinary_validation_supervisor=1, updated_at=time.time(),
                                            state='ACTIVE', result=result)),))
        except sqlite3.OperationalError:
            # A transient status-write failure leaves the last heartbeat intact.
            pass
        coordinator.stop.wait(30)
