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
    service = {'enabled': True, 'running': old, 'restarts': []}
    monkeypatch.setattr(deploy, 'PRIOR', deploy.sha(old))
    monkeypatch.setattr(deploy, 'release_policy', lambda pin: new)
    monkeypatch.setattr(deploy, 'idle_window', lambda wait: nullcontext())
    monkeypatch.setattr(deploy, 'controls', lambda: {'busy': False, 'sheet_wrapper_pickup_enabled': service['enabled'],
            'supervision_status': {'state': 'ACTIVE', 'updated_at': time.time(), 'catch_up': {'ordinary_repair_supervisor': 2}}})
    monkeypatch.setattr(deploy, 'set_pickup', lambda enabled: service.update(enabled=enabled))

    def ready(raw):
        assert service['running'] == raw

    def restart(raw):
        assert not service['enabled']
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
    assert service == {'enabled': enabled, 'restarts': [new], 'running': new}
    assert deploy.POLICY.read_bytes() == new and deploy.DROP.read_bytes() == deploy.drop_bytes(new)
    assert not deploy.PENDING.exists()


def test_heartbeat_failure_restores_policy_service_and_pickup(host, monkeypatch):
    old, new, service = host

    def unhealthy(lock):
        raise RuntimeError('scheduler unavailable')

    monkeypatch.setattr(deploy, 'heartbeat', unhealthy)
    with pytest.raises(RuntimeError, match='scheduler unavailable'):
        deploy.refresh('exact-pin', apply=True, wait=1)
    assert service == {'enabled': True, 'restarts': [new, old], 'running': old}
    assert deploy.POLICY.read_bytes() == old and deploy.DROP.read_bytes() == deploy.drop_bytes(old)
    assert not deploy.PENDING.exists()


def test_interrupted_policy_only_change_recovers(host):
    old, new, service = host
    deploy.PENDING.write_text(json.dumps({'release':'exact-pin','policy':old.decode(),'pickup':True}))
    deploy.POLICY.write_bytes(new)
    service['enabled'] = False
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
