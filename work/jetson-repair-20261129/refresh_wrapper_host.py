"""Refresh the installed ordinary wrapper host after its reviewed source release."""
import argparse
from contextlib import closing, contextmanager, ExitStack
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time

PROJECT = Path(__file__).resolve().parents[2]
TOOLS = PROJECT / 'dev/wrapper-coder/tools'
STATE = PROJECT / '.state'
TASKS = TOOLS.parent / 'tasks'
UNIT = 'wrapper-development-host.service'
UNIT_FILE = Path.home() / '.config/systemd/user' / UNIT
DROP = UNIT_FILE.with_name(UNIT + '.d') / 'normal-successfactors-repair.conf'
POLICY = STATE / 'ordinary-wrapper-auto-qualification/provider-auto-qualification.json'
PENDING = POLICY.parent / 'host-refresh-pending.json'
CLI = [str(PROJECT / '.venv/bin/python'), str(TOOLS / 'wrapper_task.py')]
PRIOR = '657419c73060799b550206385a3a4969d8438742f98dd5de358185a1b59bbfdb'
REVIEWED_MANIFEST = '059baac43e4eecca2e089435c8a9965bcf25ecc85e60a1c43814b2b074bd3a90'
UNIT_HASH = '201a985896999b4ee0c484175ed9393be0576656b4781eb2ca16db9fb1ad2c28'
MAINTENANCE_SCOPE = 'ordinary-wrapper-host-refresh'
CAPS = ['successfactors-classic-v1', 'successfactors-modern-tiles-v1']
sys.path[:0] = [str(PROJECT), str(PROJECT / 'src'), str(TOOLS)]


def sha(raw):
    return sha256(raw).hexdigest()


def checked_file(path):
    info = path.lstat()
    if (path.resolve(strict=True) != path or not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.getuid() or info.st_nlink != 1):
        raise ValueError(f'Unexpected file ownership or type at {path}')
    return path.read_bytes()


def replace(path, raw):
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as out:
            out.write(raw)
            out.flush()
            os.fsync(out.fileno())
        os.replace(name, path)
        with closing_fd(os.open(path.parent, os.O_DIRECTORY)) as parent:
            os.fsync(parent)
    finally:
        Path(name).unlink(missing_ok=True)


@contextmanager
def closing_fd(fd):
    try:
        yield fd
    finally:
        os.close(fd)


def settings(raw):
    return {'WRAPPER_WORKFLOW_REPAIR_PILOT': 'ordinary', 'WRAPPER_WORKFLOW_REPAIR_SOURCE': 'workflow',
            'WRAPPER_PROVIDER_AUTO_QUALIFICATION_POLICY_SHA256': sha(raw)}


def drop_bytes(raw):
    return ('[Service]\n' + ''.join(f'Environment={k}={v}\n' for k, v in settings(raw).items())).encode()


def release_policy(pin):
    from release_admission_bootstrap import _load_environment, _validate_runtime
    from job_search_helper import integration_release as releases, private_file_custody as custody
    from sheet_wrapper_auto_qualification import provider_policy
    if pin != REVIEWED_MANIFEST:
        raise ValueError('This script applies to the pinned reviewed release manifest.')
    release_id = 'REL-' + pin[:24]
    _load_environment(PROJECT / '.env')
    binding = _validate_runtime(PROJECT, STATE)
    manifest = json.loads(checked_file(STATE / 'native-runtime-releases' / release_id / 'manifest.json'))
    if (binding['state'] != 'COMPLETE' or binding['release_id'] != release_id
            or releases.digest(manifest) != pin or manifest['project'] != str(PROJECT)
            or releases.tree_digest(TOOLS) != manifest['wrapper_tree_sha256']['staged']):
        raise ValueError('Installed release or wrapper sources differ from the reviewed manifest.')
    if sha(checked_file(UNIT_FILE)) != UNIT_HASH:
        raise ValueError('Installed service unit changed.')
    identity = custody.named_path_identity(POLICY.parent)
    return custody.encode(provider_policy(identity, CAPS, project=PROJECT))


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, check=True, text=True, timeout=30).stdout.strip()


def repass_active():
    for path in (STATE / 'repair-retry/workers').glob('*.lock'):
        with closing_fd(os.open(path, os.O_RDONLY | os.O_NOFOLLOW)) as fd:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
    return False


def controls():
    with closing(sqlite3.connect((TASKS / 'tasks.sqlite3').as_uri() + '?mode=ro', uri=True)) as db:
        keys = ('sheet_wrapper_pickup_enabled', 'sheet_wrapper_pickup_scope', 'pilot_task',
                'queue_enabled', 'campaign_enabled', 'autopilot_enabled', 'supervision_status',
                'ordinary_validation_supervision')
        values = {k: json.loads(v) for k, v in db.execute(
            'SELECT key,value FROM settings WHERE key IN (?,?,?,?,?,?,?,?)', keys)}
        values['busy'] = any(db.execute(query).fetchone() for query in (
            "SELECT 1 FROM inference_receipts WHERE status IN ('DISPATCHING','UNCERTAIN') LIMIT 1",
            "SELECT 1 FROM tasks WHERE json_extract(state,'$.status') IN ('RUNNING','QUEUED','PAUSING') LIMIT 1",
            "SELECT 1 FROM receipts WHERE result IS NULL LIMIT 1",
        )) or any(values.get(k) for k in ('pilot_task','queue_enabled','autopilot_enabled','campaign_enabled')) or repass_active()
        if values.get('sheet_wrapper_pickup_scope') not in ('ordinary', MAINTENANCE_SCOPE) or type(values.get('sheet_wrapper_pickup_enabled')) is not bool:
            raise ValueError('Expected installed ordinary pickup controls.')
        return values


@contextmanager
def idle_window(wait):
    latest = STATE / 'scrape-first-pass/latest.json'
    deadline = time.monotonic() + wait
    while True:
        with ExitStack() as held:
            try:
                controller = held.enter_context((STATE / 'scrape-first-pass/controller.lock').open('a'))
                fcntl.flock(controller, fcntl.LOCK_EX | fcntl.LOCK_NB)
                lanes = []
                for filename in ('ordinary-repair-supervision.lock', 'ordinary-validator.lock'):
                    lock = held.enter_context((TASKS / filename).open('a'))
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    lanes.append(lock)
                if latest.exists():
                    workflow = Path(json.loads(checked_file(latest))['workflow'])
                    if workflow.parent.parent != latest.parent or not re.fullmatch('run-[0-9a-f]{32}', workflow.parent.name):
                        raise ValueError('Unexpected latest workflow path.')
                    if workflow.name != 'workflow.json' or workflow.resolve(strict=True) != workflow:
                        raise ValueError('Invalid workflow file.')
                    fd = held.enter_context(closing_fd(os.open(workflow.with_name('repair-admission.lock'),
                                                              os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)))
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                ready = not controls()['busy']
            except BlockingIOError:
                ready = False
            if ready:
                yield lanes
                return
        if time.monotonic() >= deadline:
            raise RuntimeError('Idle window unavailable. No worker was stopped.')
        time.sleep(min(5, max(0, deadline-time.monotonic())))


def host_ready(raw, *, timeout=45):
    fragment = run('systemctl', '--user', 'show', UNIT, '--property=FragmentPath', '--value')
    drops = run('systemctl', '--user', 'show', UNIT, '--property=DropInPaths', '--value')
    if fragment != str(UNIT_FILE) or str(DROP) not in drops.split():
        raise ValueError('Active service configuration does not reference the reviewed unit and drop-in.')
    until = time.monotonic() + timeout
    while True:
        try:
            pid = int(run('systemctl','--user','show',UNIT,'--property=MainPID','--value'))
            env = (Path('/proc') / str(pid) / 'environ').read_bytes().split(b'\0')
            if (pid > 0 and run('systemctl','--user','is-active',UNIT) == 'active'
                    and all(f'{k}={v}'.encode() in env for k,v in settings(raw).items())):
                run(*CLI, 'health')
                return
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        if time.monotonic() >= until:
            raise RuntimeError('Restarted host did not confirm its policy pin and health.')
        time.sleep(.5)


def restart(raw):
    run('systemctl','--user','daemon-reload')
    run('systemctl','--user','restart',UNIT)
    host_ready(raw)


def set_scope_hold(held):
    """Quiesce only this enrollment. Keep the independently owned pickup flag untouched."""
    from coordinator_store import Store
    db_path = (TASKS / 'tasks.sqlite3').as_uri() + '?mode=rw'
    with closing(sqlite3.connect(db_path, uri=True)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        result = db.execute("SELECT value FROM settings WHERE key='sheet_wrapper_pickup_scope'").fetchone()
        scope = json.loads(result[0]) if result else None
        desired = MAINTENANCE_SCOPE if held else 'ordinary'
        if scope == desired:
            return
        if scope not in ('ordinary', MAINTENANCE_SCOPE):
            raise ValueError('Operator changed pickup scope. It was preserved.')
        db.execute("UPDATE settings SET value=? WHERE key='sheet_wrapper_pickup_scope'", (json.dumps(desired),))
        Store._bump_control_generation(db)


def both_lanes_ready(values, since):
    from repair_companion import native_supervisor_ready
    now = time.time()
    lanes = (('supervision_status', 'engineering'), ('ordinary_validation_supervision', 'validation'))
    for key, lane in lanes:
        status = values.get(key) or {}
        if status.get('updated_at', 0) < since or not native_supervisor_ready(status, now, lane):
            return False
        if lane == 'validation':
            result = status.get('result') or {}
            if not result.get('state') or result['state'] in {'ORDINARY_VALIDATION_RECHECK', 'ORDINARY_VALIDATION_DISABLED'}:
                return False
    return True


def heartbeat(locks):
    # Ordinary admission stays held while each scheduler independently reports a tick.
    start = time.time()
    for lock in reversed(locks):
        fcntl.flock(lock, fcntl.LOCK_UN)
    try:
        for _ in range(120):
            if both_lanes_ready(controls(), start):
                return
            time.sleep(1)
        raise RuntimeError('Engineering and validation did not both confirm the upgraded host.')
    finally:
        for lock in locks:
            fcntl.flock(lock, fcntl.LOCK_EX)


def refresh(pin, *, apply, wait):
    target = release_policy(pin)
    if not apply:
        print(f'Reviewed policy SHA-256 {sha(target)}. No service or configuration changes.')
        return
    with idle_window(wait) as lock:
        if target != release_policy(pin):
            raise ValueError('Runtime changed during idle wait.')
        raw, drop = checked_file(POLICY), checked_file(DROP)
        control = controls()
        recovering = PENDING.exists()
        if not recovering and control['sheet_wrapper_pickup_scope'] != 'ordinary':
            raise ValueError('Another refresh owns the ordinary enrollment scope.')
        if recovering:
            saved = json.loads(checked_file(PENDING))
            original = saved['policy'].encode()
            if (saved['release'] != pin or saved.get('hold_scope') != MAINTENANCE_SCOPE or sha(original) != PRIOR
                    or raw not in (original, target) or drop not in (drop_bytes(original), drop_bytes(target))):
                raise ValueError('Incomplete refresh journal differs from this release.')
        elif raw == target and drop == drop_bytes(target):
            host_ready(target)
            if not both_lanes_ready(controls(), 0):
                raise RuntimeError('Reviewed policy is installed. Native supervision heartbeat still pending.')
            print('Installed host already uses the reviewed policy.')
            return
        else:
            original = raw
            if (sha(original) != PRIOR or drop != drop_bytes(original)
                    or json.loads(original)['capabilities'] != CAPS):
                raise ValueError('Original enrollment or installed drop-in differs from reviewed bytes.')
            host_ready(original)
        old_identity = json.loads(original)
        new_identity = json.loads(target)
        if any(old_identity.get(field) != new_identity.get(field) for field in ('schema', 'device', 'inode', 'capabilities')):
            raise ValueError('Existing provider capabilities or directory identity changed.')
        if not recovering:
            replace(PENDING, json.dumps(dict(release=pin, policy=original.decode(), hold_scope=MAINTENANCE_SCOPE)).encode())
        try:
            set_scope_hold(True)
            control = controls()
            if control['busy'] or control['sheet_wrapper_pickup_scope'] != MAINTENANCE_SCOPE:
                raise RuntimeError('Pickup changed or another task started. Service refresh deferred.')
            replace(POLICY, target)
            replace(DROP, drop_bytes(target))
            restart(target)
            if checked_file(POLICY) != target or checked_file(DROP) != drop_bytes(target):
                raise RuntimeError('Refreshed policy or drop-in readback differs.')
            heartbeat(lock)
            set_scope_hold(False)
        except BaseException:
            if controls()['busy']:
                raise RuntimeError(f'A task became active. Preserved pending checkpoint at {PENDING}.')
            replace(POLICY, original)
            replace(DROP, drop_bytes(original))
            restart(original)
            set_scope_hold(False)
            PENDING.unlink()
            raise
        PENDING.unlink()
    print(f'Native wrapper scheduler verified. Policy SHA-256 {sha(target)}.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='Measure the pinned source and prospective policy.')
    mode.add_argument('--apply', action='store_true')
    ap.add_argument('--wait-seconds', type=int, default=3600)
    args = ap.parse_args()
    refresh(REVIEWED_MANIFEST, apply=args.apply, wait=args.wait_seconds)
