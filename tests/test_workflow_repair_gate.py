"""The FIRST PASS controller owns the repair window, rather than repair execution."""

import argparse
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from job_search_helper import scrape_first_pass as workflow


COMPLETE = {'configured_backend': 'sqlite', 'ready': True, 'pending_cells': 0,
            'pending_rows': 0, 'last_error': '', 'conflicts': 0}
ORIGIN = 'CYC-000000000001'
RETRY = 'CYC-000000000002'
OTHER = 'CYC-000000000003'


def attempt(state, *, retry=None):
    result = {'request_id': 'repair-request', 'company_id': 'COMP-0594', 'state': state,
              'detail': 'verified retry result'}
    if retry is not None:
        result['retry_cycle_id'] = retry
    return result


def snapshot(*repairs, closed=False, busy=False):
    return {'origin_cycle_id': ORIGIN, 'repairs': list(repairs),
            'admission_closed': closed, 'busy': busy}


class RepairGateTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.python = self.root / '.venv/bin/python'
        self.python.parent.mkdir(parents=True)
        self.python.touch(mode=0o700)
        self.cycles = [{'id': ORIGIN, 'status': 'Complete with exceptions'}]
        self.controller = self.new_controller()
        self.controller.work = self.root / 'run-saved'
        self.controller.state = {'workflow_id': 'run-saved', 'cycle_id': ORIGIN,
                                 'stage': 'PUBLISHING', 'repair_wait_seconds': 120}

    def new_controller(self, *, resume=False):
        args = argparse.Namespace(project=str(self.root), command='run', resume=resume)
        controller = workflow.Controller(args)
        controller.probe = Mock(side_effect=lambda: {'state_dir': str(self.root), 'backend': 'sqlite',
                                                     'scraper_busy': False, 'cycles': list(self.cycles)})
        controller.helper = Mock(return_value=COMPLETE)
        controller.announce = Mock()
        return controller

    def test_opens_only_when_initial_publication_is_verified(self):
        ctl = self.controller
        ctl.helper.side_effect = [{**COMPLETE, 'pending_cells': 1}, {}, COMPLETE, COMPLETE]
        with patch.object(workflow.time, 'sleep'), patch.object(workflow.time, 'time', return_value=1000):
            ctl.publish_gate()
        self.assertEqual(ctl.state['stage'], 'REPAIRING')
        self.assertEqual(ctl.state['repair_window'], {'deadline': 1120})
        self.assertEqual(ctl.state['scrape_publication'], COMPLETE)

    def test_default_off_does_not_open_a_window(self):
        self.controller.state.pop('repair_wait_seconds')
        self.controller.publish_gate()
        self.assertEqual(self.controller.state['stage'], 'REVIEWING')
        self.assertNotIn('repair_window', self.controller.state)

    def test_pending_retry_is_waited_on_then_related_cycle_is_rechecked(self):
        ctl = self.controller
        ctl.publish_gate()
        self.cycles.append({'id': RETRY, 'status': 'Complete'})
        confirmed = attempt('confirmed', retry=RETRY)
        closed = snapshot(confirmed, closed=True)
        ctl.probe_repairs = Mock(side_effect=[snapshot(attempt('pending'), busy=True),
                                              snapshot(confirmed), closed, closed])
        with patch.object(workflow.time, 'sleep') as sleep:
            ctl.repair_gate()
        sleep.assert_called_once()
        self.assertEqual([call.kwargs for call in ctl.probe_repairs.call_args_list], [{}, {}, {'close': True}])
        self.assertEqual(ctl.state['stage'], 'PUBLISHING')
        self.assertEqual(ctl.state['repair_outcomes'], closed)
        ctl.publish_gate()
        self.assertEqual(ctl.state['stage'], 'REVIEWING')

    def test_deadline_is_persisted_and_busy_closeout_remains_resumable(self):
        ctl = self.controller
        with patch.object(workflow.time, 'time', return_value=1000):
            ctl.publish_gate()
        busy = snapshot(attempt('pending'), busy=True)
        ctl.probe_repairs = Mock(return_value=busy)
        with (patch.object(workflow.time, 'time', return_value=1125),
              self.assertRaisesRegex(workflow.Blocked, 'deadline has passed')):
            ctl.repair_gate()
        saved = json.loads((ctl.work / 'workflow.json').read_text())
        self.assertEqual(saved['stage'], 'REPAIRING')
        self.assertEqual(saved['repair_window'], {'deadline': 1120})
        self.assertEqual(saved['repair_progress'], busy)
        self.assertNotIn('repair_outcomes', saved)

        resumed = self.new_controller(resume=True)
        resumed.state, resumed.work = saved, ctl.work
        closed = snapshot({**attempt('exception'), 'detail': 'Deadline ended before Jetson pickup.'}, closed=True)
        resumed.probe_repairs = Mock(side_effect=[snapshot(attempt('pending')), closed])
        with patch.object(workflow.time, 'time', return_value=1500):
            resumed.repair_gate()
        self.assertEqual(resumed.state['repair_outcomes'], closed)
        self.assertEqual(resumed.state['repair_window'], {'deadline': 1120})

    def test_closed_receipt_cannot_hide_pending_or_unrelated_work(self):
        ctl = self.controller
        ctl.publish_gate()
        for outcome in (snapshot(attempt('pending'), closed=True),
                        snapshot(attempt('exception'), closed=True, busy=True)):
            with self.subTest(outcome=outcome):
                ctl.probe_repairs = Mock(return_value=outcome)
                with self.assertRaisesRegex(workflow.Blocked, 'unverified'):
                    ctl.repair_gate()
        self.cycles.extend([{'id': RETRY, 'status': 'Complete'}, {'id': OTHER, 'status': 'Complete'}])
        ctl.probe_repairs = Mock(return_value=snapshot(attempt('confirmed', retry=RETRY), closed=True))
        with self.assertRaisesRegex(workflow.Blocked, 'A newer scrape exists'):
            ctl.repair_gate()
        self.assertEqual(ctl.state['stage'], 'REPAIRING')

    def test_changed_closed_receipt_blocks_first_pass(self):
        ctl = self.controller
        ctl.publish_gate()
        closed = snapshot(attempt('exception'), closed=True)
        ctl.probe_repairs = Mock(return_value=closed)
        ctl.repair_gate()
        ctl.probe_repairs.return_value = snapshot(closed=True)
        with self.assertRaisesRegex(workflow.Blocked, 'Closed repair outcomes changed'):
            ctl.publish_gate()
        self.assertEqual(ctl.state['stage'], 'PUBLISHING')

    def test_cycle_added_while_checking_publication_blocks_first_pass(self):
        ctl = self.controller
        ctl.publish_gate()
        ctl.probe_repairs = Mock(return_value=snapshot(closed=True))
        ctl.repair_gate()

        def changed(*args, **kwargs):
            self.cycles.append({'id': OTHER, 'status': 'Complete'})
            return COMPLETE

        ctl.helper.side_effect = changed
        with self.assertRaisesRegex(workflow.Blocked, 'A newer scrape exists'):
            ctl.publish_gate()
        self.assertEqual(ctl.state['stage'], 'PUBLISHING')

    def test_run_resumes_a_saved_repair_window_even_when_env_no_longer_opts_in(self):
        ctl = self.controller
        self.cycles.clear()
        ctl.preflight = Mock()

        def scraped():
            self.cycles.append({'id': ORIGIN, 'status': 'Complete with exceptions'})
            ctl.save(stage='PUBLISHING', cycle_id=ORIGIN)

        ctl.scrape = Mock(side_effect=scraped)
        ctl.ai_preflight = Mock()
        ctl.probe_repairs = Mock(side_effect=KeyboardInterrupt)
        target = {'company_id': 'COMP-0594', 'provider': 'successfactors',
                  'source_revision': 'a' * 64, 'category': 'adapter_regression',
                  'evidence_code': 'unhandled_public_job_links'}
        with patch.dict(os.environ, {'JOB_SEARCH_REPAIR_WAIT_SECONDS': '120',
                                     'JOB_SEARCH_REPAIR_TARGET': json.dumps(target)}):
            with self.assertRaises(KeyboardInterrupt):
                ctl.run()
        ctl.ai_preflight.assert_not_called()
        deadline = ctl.state['repair_window']['deadline']

        resumed = self.new_controller(resume=True)
        resumed.scrape = Mock()
        resumed.ai_preflight = Mock()
        resumed.launch_review_worker = Mock()
        resumed.helper.side_effect = lambda command, *args, **kwargs: (
            {'state': 'BRIDGE_TICK_COMPLETE', 'bridge': []}
            if command == 'closeout-workflow-company-events' else COMPLETE)
        resumed.probe_repairs = Mock(return_value=snapshot(attempt('exception'), closed=True))
        with patch.dict(os.environ, {'JOB_SEARCH_REPAIR_WAIT_SECONDS': '0'}):
            self.assertEqual(resumed.run(), 0)
        resumed.scrape.assert_not_called()
        resumed.ai_preflight.assert_not_called()
        resumed.launch_review_worker.assert_called_once()
        self.assertEqual(resumed.state['status'], 'SCRAPE_COMPLETE')
        self.assertEqual(resumed.state['company_event_closeout']['state'], 'BRIDGE_TICK_COMPLETE')
        self.assertEqual(resumed.state['repair_wait_seconds'], 120)
        self.assertEqual(resumed.state['repair_window']['deadline'], deadline)

    def test_fresh_start_cannot_replace_a_saved_repair_phase(self):
        ctl = self.controller
        ctl.publish_gate()
        latest = self.root / 'scrape-first-pass/latest.json'
        existing = {'workflow': str(ctl.work / 'workflow.json')}
        workflow.atomic(latest, existing)
        fresh = self.new_controller()
        fresh.preflight = Mock()
        with self.assertRaisesRegex(workflow.Blocked, 'saved repair phase'):
            fresh.run()
        fresh.preflight.assert_not_called()
        self.assertEqual(json.loads(latest.read_text()), existing)

    def test_invalid_or_ambiguous_status_is_rejected(self):
        confirmed = attempt('confirmed', retry=RETRY)
        for invalid in (snapshot(attempt('confirmed')),
                        snapshot(confirmed, confirmed),
                        snapshot(attempt('confirmed', retry=ORIGIN)),
                        {**snapshot(), 'origin_cycle_id': OTHER}):
            with self.subTest(status=invalid), self.assertRaises(workflow.Blocked):
                workflow.repair_snapshot(invalid, ORIGIN)
