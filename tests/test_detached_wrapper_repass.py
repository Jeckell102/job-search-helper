"""Exercise the scoped retry launcher's process lease and durable release identity."""
import json
import os
import signal
import sys
import time
from contextlib import contextmanager
from hashlib import sha256

import pytest

from job_search_helper.integration_release import digest
from job_search_helper.private_file_custody import encode
from job_search_helper.qualified_release_owner import continue_scheduled_qualified
from job_search_helper.release_controller import release_and_schedule_qualified
from job_search_helper.release_qualification import open_release_qualification_owner
from job_search_helper.repair_retry import qualified_retry_request_path


@contextmanager
def released_retry(f):
    folder = f.root / 'independent-owner'
    folder.mkdir(mode=0o700)
    manifest = f.manifest
    receipt = {
        'schema': 'integration-live-release-qualification-v1',
        'result': 'PASS',
        'evidence_class': 'live_normal_dispatch',
        'release_qualification': True,
        'manifest_sha256': digest(manifest),
        'capture_manifest_sha256': 'a' * 64,
        'candidate_validation_sha256': manifest['validation_receipt_sha256'],
        'reviewed_tools_sha256': 'c' * 64,
    }
    path = folder / (manifest['release_id'] + '.json')
    path.write_bytes(encode(receipt))
    path.chmod(0o600)
    stamp = folder.stat()
    pins = dict(approval_path=folder, owner_identity=(stamp.st_dev, stamp.st_ino),
                approval_sha256=sha256(path.read_bytes()).hexdigest())
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with open_release_qualification_owner(folder, fd, expected_owner_identity=pins['owner_identity'],
                                             approved_receipt_sha256=pins['approval_sha256']) as owner:
            release = release_and_schedule_qualified(
                f.project, f.candidate, f.database, f.records, manifest,
                qualification_owner=owner, current_source_revision=lambda _: 'revision-1',
                dependency_digest=lambda: 'd' * 64, verify=lambda *_: f.verification)
        yield release, dict(pins, approval_fd=fd)
    finally:
        os.close(fd)


def eventually(probe):
    end = time.monotonic() + 4
    while time.monotonic() < end:
        value = probe()
        if value:
            return value
        time.sleep(0.02)
    pytest.fail('timed out waiting for the detached worker')


def test_exact_repass_survives_supervisor_restart_and_worker_termination():
    from test_integration_release import IntegrationReleaseTests

    fixture = IntegrationReleaseTests()
    fixture.setUp()
    launcher = fixture.project / 'job-search-scraper'
    launcher.write_text(f'#!{sys.executable}\n' + '''import json, os, sys, time
from pathlib import Path
with Path('observations').open('a') as log:
    print(json.dumps([os.getpid(), *sys.argv[1:]]), file=log, flush=True)
while not Path('finish').exists():
    time.sleep(0.02)
''')
    launcher.chmod(0o700)
    observations = fixture.project / 'observations'
    def invocations():
        return [json.loads(row) for row in observations.read_text().splitlines()] if observations.exists() else []
    try:
        with released_retry(fixture) as (release, pins):
            request_path = qualified_retry_request_path(fixture.database, release['attempt_id'])
            request = request_path.read_bytes()
            intent = fixture.state / 'repair-retry/intents' / (release['attempt_id'] + '.json')
            intent_data = intent.read_bytes()
            release_log = fixture.records / release['release_id'] / 'receipt.json'
            original_receipt = release_log.read_bytes()
            def launch(target):
                return continue_scheduled_qualified(fixture.project, target, **pins,
                                                    database=fixture.database, background=True)

            assert json.loads(request)['company_ids'] == [release['company_id']]
            assert launch(release)['retry']['state'] == 'WAITING_FOR_EXACT_RETRY'
            first = eventually(invocations)[0]
            assert first[1:4] == ['continue-qualified-repair', '--attempt-id', release['attempt_id']]
            # A fresh supervisor repeats the exact durable request while the child owns its kernel lease.
            assert launch(release)['retry']['state'] == 'WAITING_FOR_EXACT_RETRY'
            with pytest.raises(ValueError, match='does not match'):
                launch(dict(release, company_id='wrong-company'))
            os.kill(first[0], signal.SIGTERM)
            def relaunch():
                launch(release)
                calls = invocations()
                return calls if len(calls) >= 2 else None
            first, second = eventually(relaunch)
            assert second[0] != first[0] and second[1:] == first[1:]
            assert intent.read_bytes() == intent_data
            assert request_path.read_bytes() == request
            assert release_log.read_bytes() == original_receipt
    finally:
        (fixture.project / 'finish').touch()
        # The subprocess runs in the isolated fixture. Wait for its process lease
        # before removing its working directory, including on assertion failures.
        for calls in invocations():
            def exited():
                try:
                    os.kill(calls[0], 0)
                except ProcessLookupError:
                    return True
                return False
            eventually(exited)
        fixture.doCleanups()
