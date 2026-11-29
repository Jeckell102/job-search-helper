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
REVIEWED_MANIFEST = '6ce931f1957da2462a302966a45b9a0ac5cb965b0bf64bfe123199b29ba979c6'
UNIT_HASH = '201a985896999b4ee0c484175ed9393be0576656b4781eb2ca16db9fb1ad2c28'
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


def controls():
    with closing(sqlite3.connect((TASKS / 'tasks.sqlite3').as_uri() + '?mode=ro', uri=True)) as db:
        keys = ('sheet_wrapper_pickup_enabled', 'sheet_wrapper_pickup_scope', 'pilot_task',
                'queue_enabled', 'campaign_enabled', 'autopilot_enabled', 'supervision_status')
        values = {k: json.loads(v) for k, v in db.execute(
            'SELECT key,value FROM settings WHERE key IN (?,?,?,?,?,?,?)', keys)}
        values['busy'] = any(db.execute(query).fetchone() for query in (
            "SELECT 1 FROM inference_receipts WHERE status IN ('DISPATCHING','UNCERTAIN') LIMIT 1",
            "SELECT 1 FROM tasks WHERE json_extract(state,'$.status') IN ('RUNNING','QUEUED') LIMIT 1",
            "SELECT 1 FROM receipts WHERE result IS NULL LIMIT 1",
        )) or any(values.get(k) for k in ('pilot_task','queue_enabled','autopilot_enabled','campaign_enabled'))
        if values.get('sheet_wrapper_pickup_scope') != 'ordinary' or type(values.get('sheet_wrapper_pickup_enabled')) is not bool:
            raise ValueError('Expected installed ordinary pickup controls.')
        return values


@contextmanager
def idle_window(wait):
    latest = STATE / 'scrape-first-pass/latest.json'
    deadline = time.monotonic() + wait
    while True:
        with ExitStack() as held:
            try:
                for path in (STATE / 'scrape-first-pass/controller.lock', TASKS / 'ordinary-repair-supervision.lock'):
                    lock = held.enter_context(path.open('a'))
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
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
                yield lock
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


def set_pickup(enabled):
    if controls()['sheet_wrapper_pickup_enabled'] != enabled:
        run(*CLI, 'sheet-pickup-resume' if enabled else 'sheet-pickup-pause')
    if controls()['sheet_wrapper_pickup_enabled'] != enabled:
        raise RuntimeError('Could not verify ordinary pickup state.')


def heartbeat(lock):
    # Leave pickup paused and allow the new scheduler to report one tick.
    from repair_companion import native_supervisor_ready
    start = time.time()
    fcntl.flock(lock, fcntl.LOCK_UN)
    try:
        for _ in range(120):
            state = controls()['supervision_status']
            if state.get('updated_at', 0) >= start and native_supervisor_ready(state, time.time()):
                return
            time.sleep(1)
        raise RuntimeError('Native supervision did not confirm the upgraded host.')
    finally:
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
        original_enabled = controls()['sheet_wrapper_pickup_enabled']
        recovering = PENDING.exists()
        if recovering:
            saved = json.loads(checked_file(PENDING))
            original = saved['policy'].encode()
            original_enabled = saved['pickup']
            if (saved['release'] != pin or type(original_enabled) is not bool or sha(original) != PRIOR
                    or raw not in (original, target) or drop not in (drop_bytes(original), drop_bytes(target))):
                raise ValueError('Incomplete refresh journal differs from this release.')
        elif raw == target and drop == drop_bytes(target):
            host_ready(target)
            from repair_companion import native_supervisor_ready
            if not native_supervisor_ready(controls().get('supervision_status') or {}, time.time()):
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
            replace(PENDING, json.dumps(dict(release=pin, policy=original.decode(), pickup=original_enabled)).encode())
        try:
            set_pickup(False)
            if controls()['busy']:
                raise RuntimeError('Another task started. Service refresh deferred.')
            replace(POLICY, target)
            replace(DROP, drop_bytes(target))
            restart(target)
            if checked_file(POLICY) != target or checked_file(DROP) != drop_bytes(target):
                raise RuntimeError('Refreshed policy or drop-in readback differs.')
            heartbeat(lock)
            set_pickup(original_enabled)
        except BaseException:
            if controls()['busy']:
                raise RuntimeError(f'A task became active. Preserved pending checkpoint at {PENDING}.')
            replace(POLICY, original)
            replace(DROP, drop_bytes(original))
            restart(original)
            set_pickup(original_enabled)
            PENDING.unlink()
            raise
        PENDING.unlink()
    print(f'Native wrapper scheduler verified. Policy SHA-256 {sha(target)}.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--wait-seconds', type=int, default=3600)
    args = ap.parse_args()
    refresh(REVIEWED_MANIFEST, apply=args.apply, wait=args.wait_seconds)
