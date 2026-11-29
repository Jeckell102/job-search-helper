"""Independent public-validation failures must keep their original candidate."""
from contextlib import contextmanager
import json
from threading import Event, RLock
from types import SimpleNamespace
from urllib.error import HTTPError, URLError

import pytest

from job_search_helper.ats import FetchError
from job_search_helper.integration_release import digest
import ordinary_validation_retry as retry
import sheet_wrapper_pickup as pickup
import sheet_wrapper_supervision as supervision
from test_standing_wrapper_host import request


def test_transport_classification_preserves_access_holds():
    assert retry.transient(URLError(TimeoutError()))
    assert retry.transient(HTTPError('https://example.org', 503, '', None, None))
    assert retry.transient(FetchError('failed', 'Careers page network/timeout failure; board discovery did not complete.'))
    assert not retry.transient(HTTPError('https://example.org', 403, '', None, None))
    assert not retry.transient(ValueError('Classic board result range or total changed.'))
    assert not retry.transient(FetchError('blocked', 'Human verification required.'))


def test_retry_keeps_frozen_candidate_and_backs_off_repeated_transport_errors(tmp_path, monkeypatch):
    req = request('COMP-1234')
    task_id = 'WRAP-abcdef1234'
    (tmp_path / 'candidate').mkdir()
    original = tmp_path / 'candidate' / 'artifact'
    original.write_bytes(b'original immutable draft')
    monkeypatch.setattr(supervision, 'qualify', lambda *args, **kwargs: (_ for _ in ()).throw(TimeoutError()))
    monkeypatch.setattr(supervision.time, 'time', lambda: 100)
    report = supervision._check_public(None, None, tmp_path, task_id, req, {}, pilot_request=req,
                                       reuse_frozen=2, ordinary=True)
    assert report['transport_retryable'] and report['retry_after'] == 340
    assert report['validation_attempt'] == 2
    assert supervision._retry_reset(None, None, tmp_path, task_id, req, report, pilot_request=req, ordinary=True) is None
    assert original.read_bytes() == b'original immutable draft'


def test_exact_public_mismatch_marks_only_its_tested_task_for_correction(tmp_path, monkeypatch):
    import sqlite3
    db = sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE tasks(id TEXT,state TEXT); CREATE TABLE receipts(task TEXT,result TEXT);')
    req = request('COMP-1234')
    task = dict(id='WRAP-abcdef1234', sheet_wrapper_request=req, status='AWAITING_LIVE_VALIDATION')
    db.execute('INSERT INTO tasks VALUES(?,?)', (task['id'], json.dumps(task)))
    db.commit()

    @contextmanager
    def connect():
        with db:
            yield db

    store = SimpleNamespace(connect=connect, _inference_pending=lambda db: False, _require_current_repair_revision=lambda t: None)
    coordinator = SimpleNamespace(store=store, control_lock=RLock(), stop=Event())
    monkeypatch.setattr(pickup, 'registered', lambda db, request: json.loads(db.execute('SELECT state FROM tasks').fetchone()[0]))
    monkeypatch.setattr(pickup, 'enabled', lambda db: True)
    monkeypatch.setattr(retry, 'source_tree_digest', lambda folder: 'f' * 64)
    result = dict(candidate_mismatch=dict(request_sha256=digest(req), source_sha256='f' * 64),
                  reason='Classic candidate output differs from public inventory.')
    assert retry.record_defect(coordinator, tmp_path, task['id'], req, result)
    failed = json.loads(db.execute('SELECT state FROM tasks').fetchone()[0])
    assert failed['status'] == 'PAUSED_TEST_FAILURE'
    assert failed['sheet_wrapper_request'] == req and failed['checkpoint']['summary'] == result['reason']
    assert not retry.record_defect(coordinator, tmp_path, task['id'], req, result)
    with pytest.raises(ValueError, match='frozen candidate'):
        retry.record_defect(coordinator, tmp_path, task['id'], dict(req, company_id='COMP-0008'), result)
    db.close()
