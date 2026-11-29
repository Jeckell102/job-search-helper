from contextlib import nullcontext
import json
import time
import fcntl
from pathlib import Path
import pytest

import refresh_wrapper_host as deploy


@pytest.fixture
def host(tmp_path, monkeypatch):
    old = json.dumps({'capabilities': deploy.CAPS, 'tools': 'old'}).encode()
    new = json.dumps({'capabilities': deploy.CAPS, 'tools': 'new'}).encode()
    for name in ('POLICY', 'DROP', 'PENDING'):
        monkeypatch.setattr(deploy, name, tmp_path / name)
    deploy.POLICY.write_bytes(old)
    deploy.DROP.write_bytes(deploy.drop_bytes(old))
    service = {'enabled': True, 'running': old, 'restarts': [], 'scope': 'ordinary'}
    monkeypatch.setattr(deploy, 'PRIOR', deploy.sha(old))
    monkeypatch.setattr(deploy, 'release_policy', lambda pin: new)
    monkeypatch.setattr(deploy, 'idle_window', lambda wait: nullcontext())
    monkeypatch.setattr(deploy, 'controls', lambda: {'busy': False, 'sheet_wrapper_pickup_enabled': service['enabled'], 'sheet_wrapper_pickup_scope': service['scope'],
            'supervision_status': {'state': 'ACTIVE', 'updated_at': time.time(), 'catch_up': {'ordinary_repair_supervisor': 3}},
            'ordinary_validation_supervision': {'state': 'ACTIVE', 'updated_at': time.time(), 'ordinary_validation_supervisor': 1, 'result': {'state': 'ORDINARY_VALIDATION_WAITING'}}})
    monkeypatch.setattr(deploy, 'set_scope_hold', lambda held: service.update(scope=deploy.MAINTENANCE_SCOPE if held else 'ordinary'))

    def ready(raw):
        assert service['running'] == raw

    def restart(raw):
        assert service['scope'] == deploy.MAINTENANCE_SCOPE
        service['restarts'].append(raw)
        service['running'] = raw

    monkeypatch.setattr(deploy, 'host_ready', ready)
    monkeypatch.setattr(deploy, 'restart', restart)
    monkeypatch.setattr(deploy, 'heartbeat', lambda lock: ready(new))
    return old, new, service


@pytest.mark.parametrize('enabled', [True, False])
def test_refresh_preserves_original_controls_and_reruns(host, enabled):
    _, new, service = host
    service['enabled'] = enabled
    deploy.refresh('exact-pin', apply=True, wait=1)
    deploy.refresh('exact-pin', apply=True, wait=1)
    assert service == {'enabled': enabled, 'restarts': [new], 'running': new, 'scope': 'ordinary'}
    assert deploy.POLICY.read_bytes() == new and deploy.DROP.read_bytes() == deploy.drop_bytes(new)
    assert not deploy.PENDING.exists()


def test_heartbeat_failure_restores_policy_service_and_pickup(host, monkeypatch):
    old, new, service = host

    def unhealthy(lock):
        raise RuntimeError('scheduler unavailable')

    monkeypatch.setattr(deploy, 'heartbeat', unhealthy)
    with pytest.raises(RuntimeError, match='scheduler unavailable'):
        deploy.refresh('exact-pin', apply=True, wait=1)
    assert service == {'enabled': True, 'restarts': [new, old], 'running': old, 'scope': 'ordinary'}
    assert deploy.POLICY.read_bytes() == old and deploy.DROP.read_bytes() == deploy.drop_bytes(old)
    assert not deploy.PENDING.exists()


def test_interrupted_policy_only_change_recovers(host):
    old, new, service = host
    deploy.PENDING.write_text(json.dumps({'release':'exact-pin','policy':old.decode(),'hold_scope':deploy.MAINTENANCE_SCOPE}))
    deploy.POLICY.write_bytes(new)
    service['scope'] = deploy.MAINTENANCE_SCOPE
    deploy.refresh('exact-pin', apply=True, wait=1)
    assert service['enabled'] and service['running'] == new
    assert deploy.DROP.read_bytes() == deploy.drop_bytes(new)


def test_changed_drop_in_is_preserved(host):
    _, _, service = host
    deploy.DROP.write_text('[Service]\n# independently changed\n')
    with pytest.raises(ValueError, match='drop-in'):
        deploy.refresh('exact-pin', apply=True, wait=1)
    assert not service['restarts'] and service['enabled']


@pytest.mark.parametrize('locked', [True, False])
def test_busy_lane_or_workflow_is_never_interrupted(tmp_path, monkeypatch, locked):
    state = tmp_path/'state'
    workflows = state/'scrape-first-pass'
    workflows.mkdir(parents=True)
    tasks = tmp_path/'tasks'
    tasks.mkdir()
    monkeypatch.setattr(deploy, 'STATE', state)
    monkeypatch.setattr(deploy, 'TASKS', tasks)
    monkeypatch.setattr(deploy, 'controls', lambda: {'busy': not locked})
    with (workflows/'controller.lock').open('a') as owner:
        if locked:
            fcntl.flock(owner, fcntl.LOCK_EX)
        with pytest.raises(RuntimeError, match='Idle window unavailable'):
            with deploy.idle_window(0):
                pytest.fail('Busy lane admitted')

def test_validation_lock_preserves_an_inflight_public_witness(tmp_path, monkeypatch):
    state = tmp_path/'state'
    (state/'scrape-first-pass').mkdir(parents=True)
    tasks = tmp_path/'tasks'
    tasks.mkdir()
    monkeypatch.setattr(deploy, 'STATE', state)
    monkeypatch.setattr(deploy, 'TASKS', tasks)
    monkeypatch.setattr(deploy, 'controls', lambda: {'busy': False})
    with (tasks/'ordinary-validator.lock').open('a') as witness:
        fcntl.flock(witness, fcntl.LOCK_EX)
        with pytest.raises(RuntimeError, match='Idle window unavailable'):
            with deploy.idle_window(0):
                pytest.fail('Validation was in flight')


@pytest.mark.parametrize('key', ['supervision_status', 'ordinary_validation_supervision'])
def test_both_native_generations_must_report_after_restart(key):
    now = time.time()
    status = dict(supervision_status=dict(state='ACTIVE', updated_at=now, catch_up={'ordinary_repair_supervisor': 3}),
                  ordinary_validation_supervision=dict(state='ACTIVE', updated_at=now, ordinary_validation_supervisor=1, result={'state': 'ORDINARY_VALIDATION_WAITING'}))
    assert deploy.both_lanes_ready(status, now)
    status[key]['updated_at'] = now - 1
    assert not deploy.both_lanes_ready(status, now)
    del status[key]
    assert not deploy.both_lanes_ready(status, 0)

@pytest.mark.parametrize('result', [None, 'ORDINARY_VALIDATION_DISABLED', 'ORDINARY_VALIDATION_RECHECK'])
def test_live_but_faulted_validation_cannot_confirm_enrollment(result):
    now = time.time()
    status = {'supervision_status': {'state': 'ACTIVE', 'updated_at': now, 'catch_up': {'ordinary_repair_supervisor': 3}},
              'ordinary_validation_supervision': {'state': 'ACTIVE', 'updated_at': now,
                                                  'ordinary_validation_supervisor': 1, 'result': {'state': result}}}
    assert not deploy.both_lanes_ready(status, now)

def test_operator_pause_during_refresh_survives_enrollment(host, monkeypatch):
    _, _, service = host
    def operator_pause(_):
        service['enabled'] = False
    monkeypatch.setattr(deploy, 'heartbeat', operator_pause)
    deploy.refresh('exact-pin', apply=True, wait=1)
    assert not service['enabled'] and service['scope'] == 'ordinary'


def test_scope_hold_fences_legacy_and_new_pickup_without_overwriting_operator_pause(tmp_path, monkeypatch):
    from sheet_wrapper_pickup import enabled
    from coordinator_store import Store

    monkeypatch.setattr(deploy, 'TASKS', tmp_path)
    monkeypatch.setenv('WRAPPER_WORKFLOW_REPAIR_PILOT', 'ordinary')
    store = Store(tmp_path)
    with store.connect() as db:
        db.execute("INSERT OR REPLACE INTO settings VALUES ('sheet_wrapper_pickup_scope',?)", (json.dumps('ordinary'),))
        db.execute("INSERT OR REPLACE INTO settings VALUES ('sheet_wrapper_pickup_enabled','true')")
        assert enabled(db)
    deploy.set_scope_hold(True)
    with store.connect() as db:
        assert not enabled(db)
        db.execute("UPDATE settings SET value='false' WHERE key='sheet_wrapper_pickup_enabled'")
    deploy.set_scope_hold(False)
    with store.connect() as db:
        assert not enabled(db)
        assert db.execute("SELECT value FROM settings WHERE key='sheet_wrapper_pickup_scope'").fetchone() == ('"ordinary"',)

def test_detached_company_repass_blocks_restart(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'STATE', tmp_path)
    leases = tmp_path/'repair-retry/workers'
    leases.mkdir(parents=True)
    with (leases/'company-retry.lock').open('a') as worker:
        fcntl.flock(worker, fcntl.LOCK_EX)
        assert deploy.repass_active()
    assert not deploy.repass_active()


def test_operator_pause_survives_heartbeat_failure_and_rollback(host, monkeypatch):
    old, _, service = host
    def withdraw(_):
        service['enabled'] = False
        raise RuntimeError('validator unavailable')
    monkeypatch.setattr(deploy, 'heartbeat', withdraw)
    with pytest.raises(RuntimeError, match='validator unavailable'):
        deploy.refresh('exact-pin', apply=True, wait=1)
    assert not service['enabled'] and service['scope'] == 'ordinary' and service['running'] == old
