import json
import sqlite3
from contextlib import contextmanager
from threading import Event
from types import SimpleNamespace

import pytest
import sheet_wrapper_activation as activation
import sheet_wrapper_pickup as pickup
from ordinary_validation_lane import try_lock


def test_native_runtime_release_has_no_ordinary_child(tmp_path, monkeypatch):
    database = tmp_path / 'state.db'
    database.touch()
    before = 'REL-' + 'b' * 24
    native = tmp_path / 'native-runtime-releases' / before
    native.mkdir(parents=True)
    (native / 'receipt.json').write_text('{"schema":"native-runtime-operation"}')
    monkeypatch.setattr(activation, 'assert_release_settled', lambda _: dict(
        release_id=before, state='COMPLETE', record=str(native)))
    assert not activation.outstanding_repass(None, database, 'REL-' + 'e' * 24)


def test_stop_and_witness_pending_at_install_fence(tmp_path, monkeypatch):
    dbfile = tmp_path / 'tasks.sqlite3'
    req = dict(company_id='COMP-1111')
    task_id = 'WRAP-123456789a'
    task = dict(id=task_id, sheet_wrapper_request=req, status='AWAITING_LIVE_VALIDATION', stop_requested=False)

    @contextmanager
    def connect():
        db = sqlite3.connect(dbfile, timeout=.05)
        try:
            with db:
                yield db
        finally:
            db.close()

    with connect() as db:
        db.executescript('CREATE TABLE tasks (id TEXT, state TEXT); CREATE TABLE settings(key TEXT,value TEXT); CREATE TABLE receipts(task TEXT,result TEXT);')
        db.execute('INSERT INTO tasks VALUES (?,?)', (task_id, json.dumps(task)))
    store = SimpleNamespace(base=tmp_path, connect=connect, _require_disk_capacity=lambda db: None,
                            _inference_pending=lambda db: False)
    ctl = SimpleNamespace(store=store, stop=Event())
    monkeypatch.setattr(pickup, 'registered', lambda db, req: json.loads(db.execute('SELECT state FROM tasks').fetchone()[0]))
    monkeypatch.setattr(activation, 'enabled', lambda db: True)
    with try_lock(tmp_path / 'ordinary-release-source.lock', shared=True):
        with pytest.raises(activation.UnfinishedScrapeWork):
            with activation.release_controls(ctl, task_id, req):
                pytest.fail('Install raced witness sealing')
    with activation.release_controls(ctl, task_id, req):
        with connect() as other, pytest.raises(sqlite3.OperationalError, match='locked'):
            other.execute('UPDATE tasks SET state=?', (json.dumps(dict(task, stop_requested=True)),))
    with connect() as other:
        other.execute('UPDATE tasks SET state=?', (json.dumps(dict(task, stop_requested=True)),))
    with pytest.raises(ValueError, match='controls changed'):
        with activation.release_controls(ctl, task_id, req):
            pytest.fail('Operator pause was lost')
