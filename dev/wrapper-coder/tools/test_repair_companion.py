import fcntl
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from repair_companion import native_scheduler_active, native_supervisor_ready, run_exclusive_tick


class CompanionTests(unittest.TestCase):
    def test_contending_ticker_skips_work_and_release_allows_next(self):
        with TemporaryDirectory() as directory:
            def forbidden():
                self.fail('another process owns admission')
            nested = run_exclusive_tick(directory, lambda: run_exclusive_tick(directory, forbidden))
            self.assertEqual(nested, {'state': 'ORDINARY_REPAIR_SUPERVISION_BUSY'})
            self.assertEqual(run_exclusive_tick(directory, lambda: 3), 3)

    def test_stale_scheduler_lock_file_does_not_count_as_a_worker(self):
        with TemporaryDirectory() as directory:
            base = Path(directory)
            self.assertFalse(native_scheduler_active(base))
            with (base / 'scheduler.lock').open('w') as native:
                fcntl.flock(native, fcntl.LOCK_EX)
                self.assertTrue(native_scheduler_active(base))
            self.assertFalse(native_scheduler_active(base))

    def test_requires_fresh_upgraded_native_heartbeat_before_retiring(self):
        heartbeat = {'state': 'ACTIVE', 'updated_at': 100, 'catch_up': {'ordinary_repair_supervisor': 3}}
        self.assertTrue(native_supervisor_ready(heartbeat, 101))
        self.assertFalse(native_supervisor_ready(heartbeat, 300))
        self.assertFalse(native_supervisor_ready({**heartbeat, 'catch_up': {}}, 101))


    def test_validation_confirms_only_its_own_native_heartbeat(self):
        mark = {'state': 'ACTIVE', 'ordinary_validation_supervisor': 1, 'updated_at': 100}
        self.assertTrue(native_supervisor_ready(mark, 101, 'validation'))
        self.assertFalse(native_supervisor_ready(mark, 101, 'engineering'))
        self.assertFalse(native_supervisor_ready(mark, 220, 'validation'))
        self.assertFalse(native_supervisor_ready({'state': 'ACTIVE', 'updated_at': 100,
            'catch_up': {'ordinary_repair_supervisor': 3}}, 101, 'validation'))

    def test_receipt_paths_separate_the_two_processes(self):
        from repair_companion import companion_name
        self.assertNotEqual(companion_name('validation'), companion_name('engineering'))
