"""Run repair intake and follow-up while the existing host owns model execution."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from threading import Event
import time


def run_exclusive_tick(base, callback):
    """Serialize an ordinary repair tick across native host and companion."""
    lock = Path(base) / 'ordinary-repair-supervision.lock'
    with lock.open('a') as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return {'state': 'ORDINARY_REPAIR_SUPERVISION_BUSY'}
        return callback()


def native_scheduler_active(directory):
    try:
        scheduler = (directory / 'scheduler.lock').open('r')
    except FileNotFoundError:
        return False
    with scheduler:
        try:
            fcntl.flock(scheduler, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False


def native_supervisor_ready(host, now, lane='engineering'):
    if host.get('state') != 'ACTIVE' or not 0 <= now - host.get('updated_at', 0) < 120:
        return False
    if lane == 'validation':
        return host.get('ordinary_validation_supervisor') == 1
    return (host.get('catch_up') or {}).get('ordinary_repair_supervisor') == 3


def companion_name(lane):
    return 'repair-validation-companion' if lane == 'validation' else 'repair-companion'


def one_tick(lane):
    import host_server
    from job_search_helper.integration_release import _write_json

    coordinator = host_server.build_coordinator()
    directory = Path(coordinator.store.base)
    start = time.time()
    try:
        with coordinator.store.connect() as db:
            name = 'ordinary_validation_supervision' if lane == 'validation' else 'supervision_status'
            row = db.execute("SELECT value FROM settings WHERE key=?", (name,)).fetchone()
        host = json.loads(row[0]) if row else {}
        if not native_scheduler_active(directory):
            result = {'state': 'WAITING_FOR_NATIVE_SCHEDULER'}
        elif native_supervisor_ready(host, start, lane):
            result = {'state': 'NATIVE_HOST_SUPERVISING'}
        elif lane == 'validation':
            result = host_server.ordinary_validation_tick(coordinator)
        else:
            result = host_server.scoped_workflow_catch_up(coordinator)
    except Exception as exc:
        result = {'state': 'REPAIR_SUPERVISION_RETRY', 'error': str(exc)[:300]}
    status = {'lane': lane, 'pid': os.getpid(), 'started_at': start, 'checked_at': time.time(), 'result': result}
    _write_json(directory / (companion_name(lane) + '.json'), status)
    print(json.dumps(status), flush=True)
    return result['state']


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch', action='store_true', help='Poll until the upgraded native host takes over.')
    parser.add_argument('--lane', choices=('engineering', 'validation'), default='engineering')
    args = parser.parse_args(argv)
    lane = args.lane
    if (os.environ.get('WRAPPER_WORKFLOW_REPAIR_PILOT') != 'ordinary'
            or os.environ.get('WRAPPER_WORKFLOW_REPAIR_SOURCE', 'workflow') != 'workflow'):
        parser.error('Use the same ordinary-workflow enrollment as the wrapper host.')
    if not args.watch:
        return int(one_tick(lane) == 'REPAIR_SUPERVISION_RETRY')
    script = Path(__file__).resolve()
    directory = script.parents[1] / 'tasks'
    with (directory / (companion_name(lane) + '.lock')).open('a') as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(json.dumps({'state': 'REPAIR_COMPANION_ALREADY_RUNNING'}))
            return 0
        stopped = Event()
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, lambda *_: stopped.set())
        while not stopped.is_set():
            # A new interpreter picks up each completed release. Only the
            # native host owns the scheduler and runs the model.
            child = subprocess.run([sys.executable, '-B', str(script), '--lane', lane], check=False)
            if child.returncode == 0:
                status = json.loads((directory / (companion_name(lane) + '.json')).read_text())
                if status['result']['state'] == 'NATIVE_HOST_SUPERVISING':
                    return 0
            stopped.wait(30)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
