"""One public helper command contract for package and checkout entrypoints."""
from unittest.mock import patch
import unittest

class LauncherTests(unittest.TestCase):
    def test_start_uses_scraper_defaults_and_other_commands_keep_helper_routing(self):
        from job_search_helper import launcher
        with patch.object(launcher.os, 'execv', side_effect=SystemExit) as admitted, patch('job_search_helper.cli.main', return_value=23) as helper:
            with self.assertRaises(SystemExit):
                launcher.main(['start', '--resume'])
            executable, argv = admitted.call_args.args
            self.assertEqual(executable, launcher.sys.executable)
            self.assertTrue(argv[3].endswith('release_admission_bootstrap.py'))
            self.assertEqual(argv[4:], ['start', '--resume'])
            helper.assert_not_called()
            self.assertEqual(launcher.main(['status']), 23)
            helper.assert_called_once_with(['status'])

    def test_review_recovery_runs_independently_of_scraper_admission(self):
        from job_search_helper import launcher
        with patch('job_search_helper.scrape_first_pass.main', return_value=17) as review:
            for public, internal in [('review-resume', 'worker'), ('review-status', 'status')]:
                with self.subTest(command=public):
                    self.assertEqual(launcher.main([public, '--workflow-id', 'run-id']), 17)
                    review.assert_called_with([internal, '--workflow-id', 'run-id'])

    def test_package_entrypoint_uses_shared_dispatch(self):
        import tomllib
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        project = tomllib.loads((root / 'pyproject.toml').read_text())
        self.assertEqual(project['project']['scripts']['job-search-helper'], 'job_search_helper.launcher:main')
