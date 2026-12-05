"""Disposable focused test of the explicitly selected correction gate."""
import json
from pathlib import Path
from threading import Event
from types import SimpleNamespace
import pytest
import iteris_reviewed_correction as correction
from coordinator_store import Store
from job_search_helper.ordinary_wrapper_attempts import attempt_key
import sheet_wrapper_pickup as pickup

def test_explicit_selected_correction_only(monkeypatch,tmp_path):
    monkeypatch.setenv('WRAPPER_WORKFLOW_REPAIR_PILOT','ordinary')
    store=Store(tmp_path/'store',company_revision_resolver=lambda _:'a'*64)
    pickup.set_enabled(store,False)
    request={'company_id':'COMP-0843','cycle_id':'CYC-0123456789AB','source_revision':'a'*64,
             'failure_fingerprint':'b'*64,'category':'adapter_regression','evidence_code':'unsupported_public_ats_link'}
    state=dict(id='WRAP-123456789a',status='PAUSED',activated_at=None,
               sheet_wrapper_request=request,ordinary_wrapper_predecessor=None,
               iteris_reviewed_correction=correction.binding(request))
    with store.connect() as db:
        for name in ('queue_enabled','campaign_enabled','autopilot_enabled'):
            db.execute('INSERT OR REPLACE INTO settings VALUES (?,?)',(name,'false'))
        db.execute('INSERT INTO tasks VALUES (?,?)',(state['id'],json.dumps(state)))
        db.execute('INSERT INTO settings VALUES (?,?)',(attempt_key(request,1),json.dumps(state['id'])))
        assert not correction.selected_activation(db,state)
        token=correction.SELECTED.set(state['id'])
        try:
            assert correction.selected_activation(db,state)
            assert not correction.selected_activation(db,dict(state,id='WRAP-123456789b'))
            db.execute('UPDATE settings SET value=? WHERE key=?',('true','queue_enabled'))
            assert not correction.selected_activation(db,state)
        finally: correction.SELECTED.reset(token)

def test_reviewed_patch_payloads_bind_exact_files():
    edits=correction.payloads()
    assert [a['path'] for _,a,_ in edits] == [correction.PARSER,correction.PROVIDER]
    assert edits[0][1]['sha256']==correction.BEFORE
    assert edits[0][2]==correction.AFTER
    assert edits[1][2]==correction.PROVIDER_SHA
