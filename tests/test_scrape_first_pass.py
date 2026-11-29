import argparse
import json
from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from job_search_helper import scrape_first_pass as c


def claim(key='job-1', token='token-1'):
    return dict(job_key=key, source_hash='hash', claim_token=token, input_version=1,
                job_title='Field Applications Engineer', score=3, evidence_missing=True)


def decision(key='job-1'):
    return dict(job_key=key, source_hash='hash', decision='RESCUE',
                reason='Field applications engineering aligns with customer technical work.', policy_conflicts=[])


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def controller(self):
        python = self.root / '.venv/bin/python'
        python.parent.mkdir(parents=True, exist_ok=True)
        if not python.exists():
            python.symlink_to(sys.executable)
        args = argparse.Namespace(project=str(self.root), batch_size=25, max_wait_checks=1,
                                  fetch_workers=5, scrape_timeout=1, review_timeout=1,
                                  command='run', resume=False, codex=None)
        ctl = c.Controller(args)
        ctl.work = self.root
        ctl.state = {'stage': 'REVIEWING', 'review_run_id': 'owned-run', 'workflow_id': 'fixture-workflow'}
        ctl.announce = Mock()
        return ctl

    def test_pending_publication_never_passes(self):
        good = dict(configured_backend='sqlite', ready=True, pending_cells=0,
                    pending_rows=0, last_error='', conflicts=4)
        self.assertTrue(c.publication_ready(good))
        for change in ({'pending_cells': 1}, {'pending_rows': 1}, {'last_error': 'failed'},
                       {'ready': False}, {'configured_backend': 'sheets'}):
            self.assertFalse(c.publication_ready({**good, **change}))
        self.assertFalse(c.publication_ready({}))





    def test_live_prompt_requires_actual_successful_connector_result(self):
        content = 'FIRST PASS RESCUE PASS ' + ('policy text ' * 150)
        item = {'type': 'mcp_tool_call', 'tool': 'google_drive.get_document', 'status': 'completed',
                'result': {'structured_content': {'documentId': c.PROMPT_ID,
                    'tabs': [{'body': {'content': [{'paragraph': {'elements': [
                        {'textRun': {'content': content}}]}}]}}]}}}
        self.assertEqual(c.extract_prompt([{'type': 'item.completed', 'item': item}]), content)
        for changed in ({**item, 'status': 'failed'},
                        {**item, 'result': {'structured_content': {'documentId': 'wrong'}}},
                        {'type': 'agent_message', 'text': content}):
            with self.assertRaises(c.Blocked):
                c.extract_prompt([{'type': 'item.completed', 'item': changed}])

    def test_receipt_parser_rejects_partial_or_trailing_garbage(self):
        path = self.root / 'stdout'
        path.write_text('Progress\n{"pass":1,"run_id":"id"}\n')
        self.assertEqual(c.parse_json_file(path)['run_id'], 'id')
        for text in ('{"pass":', '{"pass":1}\nerror'):
            path.write_text(text)
            with self.assertRaises(c.Blocked):
                c.parse_json_file(path)

    def test_cycle_binding_rejects_old_ambiguous_or_superseded_cycle(self):
        ctl = self.controller()
        ctl.state = {'before_cycles': ['old']}
        with self.assertRaises(c.Blocked):
            ctl.select_cycle({'cycles': [{'id': 'old'}]})
        self.assertEqual(ctl.select_cycle({'cycles': [{'id': 'old'}, {'id': 'new'}]})['id'], 'new')
        with self.assertRaises(c.Blocked):
            ctl.select_cycle({'cycles': [{'id': 'new'}, {'id': 'extra'}]})
        ctl.state['cycle_id'] = 'new'
        with self.assertRaises(c.Blocked):
            ctl.select_cycle({'cycles': [{'id': 'new'}, {'id': 'extra'}]})

    def test_finished_scrape_recovery_skips_rescrape(self):
        ctl = self.controller()
        ctl.state = {'stage': 'SCRAPING', 'before_cycles': ['old']}
        ctl.probe = Mock(return_value={'scraper_busy': False,
            'cycles': [{'id': 'old'}, {'id': 'new', 'status': 'Complete with exceptions'}]})
        ctl.command = Mock()
        ctl.scrape()
        ctl.command.assert_not_called()
        self.assertEqual(ctl.state['stage'], 'PUBLISHING')
        self.assertEqual(ctl.state['cycle_id'], 'new')

    def test_active_scraper_prevents_duplicate(self):
        ctl = self.controller()
        ctl.probe = Mock(return_value={'scraper_busy': True})
        ctl.command = Mock()
        with self.assertRaises(c.Blocked):
            ctl.scrape()
        ctl.command.assert_not_called()

    def test_user_options_reach_internal_worker_without_public_start_recursion(self):
        ctl = self.controller()
        ctl.state = {'stage': 'SCRAPE_PENDING', 'before_cycles': ['old'],
                     'scraper_args': ['--fetch-workers', '15', '--no-browser-fallback']}
        ctl.probe = Mock(side_effect=[{'scraper_busy': False, 'cycles': [{'id': 'old'}]},
            {'scraper_busy': False, 'cycles': [{'id': 'old'}, {'id': 'new', 'status': 'Complete'}]}])
        ctl.command = Mock(return_value=(0, self.root/'scrape.stdout'))
        ctl.scraper_admission_fd = os.open(self.root, os.O_RDONLY)
        ctl.scrape()
        argv = ctl.command.call_args.args[0]
        self.assertEqual(argv[0], str(ctl.python))
        self.assertEqual(argv[argv.index('-m'):], ['-m', 'job_search_helper.scrape_worker',
                                                   'start', '--fetch-workers', '15', '--no-browser-fallback'])
        self.assertTrue(ctl.command.call_args.kwargs['inherit_scraper_admission'])
        self.assertEqual(ctl.state['stage'], 'PUBLISHING')

    def test_only_final_sync_error_can_advance_completed_scan_to_publication(self):
        for text, accepted in [('ERROR: Final Sheets sync incomplete; pending changes remain saved locally: 2 cells', True),
                               ('ERROR: unrelated error', False)]:
            ctl = self.controller()
            ctl.state = {'stage':'SCRAPE_PENDING', 'before_cycles':['old']}
            ctl.probe = Mock(side_effect=[{'scraper_busy':False,'cycles':[{'id':'old'}]},
                {'scraper_busy':False,'cycles':[{'id':'old'},{'id':'new','status':'Complete'}]}])
            (self.root/'scrape.stderr').write_text(text)
            ctl.command = Mock(return_value=(1,self.root/'scrape.stdout'))
            if accepted:
                ctl.scrape()
                self.assertEqual(ctl.state['stage'], 'PUBLISHING')
            else:
                with self.assertRaises(c.Blocked): ctl.scrape()

    def test_recovery_binds_exact_cycle_and_never_scrapes_or_reviews_twice(self):
        ctl = self.controller()
        ctl.state = None
        ctl.args.command = 'review'; ctl.args.cycle = 'finished'
        ctl.probe = Mock(return_value={'state_dir':str(self.root), 'scraper_busy':False,
                                      'cycles':[{'id':'finished','status':'Complete'}]})
        ctl.preflight = Mock(); ctl.ai_preflight = Mock(); ctl.scrape = Mock()
        ctl.publish_gate = Mock(side_effect=lambda: ctl.save(stage='REVIEWING'))
        ctl.review = Mock(side_effect=lambda: ctl.save(stage='COMPLETE'))
        ctl.launch_review_worker = Mock()
        self.assertEqual(ctl.run(), 0)
        ctl.scrape.assert_not_called()
        ctl.review.assert_not_called()
        ctl.launch_review_worker.assert_called_once()
        folder = ctl.work
        self.assertEqual(ctl.state['cycle_id'], 'finished')
        worker = self.controller()
        worker.ai_preflight = ctl.ai_preflight
        worker.review = Mock(side_effect=lambda: worker.save(stage="COMPLETE"))
        worker.run_review_worker(folder)
        worker.review.assert_called_once()
        self.assertEqual(ctl.run(), 0)
        ctl.scrape.assert_not_called()
        worker.run_review_worker(folder)
        worker.review.assert_called_once()

    def test_recovery_rejects_wrong_cycle_and_active_scraper(self):
        for busy, requested in [(False,'old'),(True,'finished')]:
            ctl=self.controller(); ctl.state=None
            ctl.args.command='review'; ctl.args.cycle=requested
            ctl.probe=Mock(return_value={'state_dir':str(self.root),'scraper_busy':busy,
                                       'cycles':[{'id':'finished','status':'Complete'}]})
            ctl.preflight=Mock(); ctl.review=Mock()
            with self.assertRaises(c.Blocked): ctl.run()
            ctl.preflight.assert_not_called(); ctl.review.assert_not_called()

    def test_start_does_not_resolve_codex_during_initialization(self):
        for command in ('run', 'review', 'check'):
            args = argparse.Namespace(project=str(self.root), command=command, codex='/missing/codex')
            with patch.object(Path, 'is_file', return_value=True), \
                 patch.object(c.os, 'access', return_value=True), \
                 patch.object(c, 'resolve_codex', side_effect=c.Blocked('Missing Codex')) as resolve:
                ctl = c.Controller(args)
            resolve.assert_not_called()
            self.assertIsNone(ctl.codex)

    def collection_controller(self):
        """Exercise real orchestration with isolated state and fake external commands."""
        ctl = self.controller()
        ctl.state = None
        cycles = []
        ctl.probe = Mock(side_effect=lambda: dict(state_dir=str(self.root), backend='sqlite',
                                                 scraper_busy=False, cycles=list(cycles)))
        good = dict(configured_backend='sqlite', ready=True, pending_cells=0,
                    pending_rows=0, last_error='', conflicts=0)
        calls = []

        def command(argv, name, **kwargs):
            calls.append(name)
            path = ctl.work / (name + '.stdout')
            if name == 'scrape':
                self.assertEqual(ctl.state['stage'], 'SCRAPING')
                self.assertEqual(argv[-2:], ['--fetch-workers', '5'])
                cycles.append({'id': 'finished', 'status': 'Complete'})
            elif name == 'storage-status':
                c.atomic(path, good)
            elif name == 'preflight':
                c.atomic(path, {'schema': True})
            elif name == 'codex-login':
                self.assertEqual(ctl.state['stage'], 'REVIEWING')
                self.assertEqual(ctl.state['cycle_id'], 'finished')
                self.assertEqual(ctl.state['scrape_publication'], good)
            return 0, path

        ctl.command = Mock(side_effect=command)
        ctl.fetch_prompt = Mock()
        response = self.root / 'model-response.txt'
        response.write_text('MODEL_CHECK_OK')
        ctl.codex_command = Mock(return_value=(response, []))
        ctl.review = Mock(side_effect=lambda: ctl.save(stage='COMPLETE', status='DRAINED'))
        return ctl, calls

    def test_quota_failure_and_retry_are_independent_of_completed_scrape(self):
        ctl, calls = self.collection_controller()
        ctl.launch_review_worker = Mock()
        self.assertEqual(ctl.run(), 0)
        folder = ctl.work
        scrape_receipt = (folder / 'workflow.json').read_bytes()
        self.assertEqual(json.loads(scrape_receipt)['status'], 'SCRAPE_COMPLETE')
        self.assertEqual(calls, ['preflight', 'google-sheets-preflight', 'storage-status',
                                 'scrape', 'storage-status'])
        ctl.review.assert_not_called()
        ctl.launch_review_worker.assert_called_once()

        worker, worker_calls = self.collection_controller()
        worker.fetch_prompt.side_effect = c.Blocked('Usage limit reached')
        with patch.object(c, 'resolve_codex', return_value='/codex'), self.assertRaises(c.Blocked):
            worker.run_review_worker(folder)
        worker.review.assert_not_called()
        self.assertIn('Usage limit', (folder / 'review-handoff.json').read_text())
        self.assertEqual((folder / 'workflow.json').read_bytes(), scrape_receipt)

        worker.fetch_prompt.side_effect = None
        ctl.args.resume = True
        self.assertEqual(ctl.run(), 0)
        self.assertEqual(ctl.work, folder)
        with patch.object(c, 'resolve_codex', return_value='/codex'):
            worker.run_review_worker(folder)
            worker.run_review_worker(folder)
        self.assertEqual(calls.count('scrape'), 1)
        self.assertEqual(worker_calls, ['codex-login', 'codex-login'])
        worker.review.assert_called_once()

    def test_worker_uses_per_workflow_lock_and_preserves_legacy_review_identity(self):
        ctl = self.controller()
        folder = self.root / 'scrape-first-pass' / ('run-' + 'a' * 32)
        folder.mkdir(parents=True)
        ctl.work = folder
        ctl.state.update(workflow_id=folder.name, codex_session_id='paused-session')
        ctl.prepare_handoff()
        worker = self.controller()
        worker.ai_preflight = Mock()
        worker.review = Mock(side_effect=lambda: worker.save(stage='COMPLETE'))
        with c.exclusive(folder / 'review-worker.lock'), self.assertRaises(c.Blocked):
            worker.run_review_worker(folder)
        worker.ai_preflight.assert_not_called()
        with c.exclusive(folder.parent / 'controller.lock'):
            worker.run_review_worker(folder)
        self.assertEqual(worker.state['review_run_id'], 'owned-run')
        self.assertEqual(worker.state['codex_session_id'], 'paused-session')
        worker.review.assert_called_once()

    def test_spawn_error_leaves_review_retryable_after_scrape_success(self):
        ctl, calls = self.collection_controller()
        with patch.object(c.subprocess, 'Popen', side_effect=OSError('launch failed')):
            self.assertEqual(ctl.run(), 0)
        folder = ctl.work
        self.assertEqual(json.loads((folder / 'workflow.json').read_text())['status'], 'SCRAPE_COMPLETE')
        self.assertTrue((folder / 'review-handoff.json').exists())
        ctl.args.resume = True
        ctl.launch_review_worker = Mock()
        self.assertEqual(ctl.run(), 0)
        self.assertEqual(ctl.work, folder)
        ctl.launch_review_worker.assert_called_once()
        self.assertEqual(calls.count('scrape'), 1)

    def test_explicit_check_still_checks_ai_without_scraping(self):
        ctl = self.controller()
        ctl.state = None
        ctl.args.command = 'check'
        ctl.probe = Mock(return_value={'state_dir': str(self.root)})
        ctl.preflight = Mock()
        ctl.ai_preflight = Mock(side_effect=c.Blocked('AI unavailable'))
        ctl.scrape = Mock()
        with self.assertRaisesRegex(c.Blocked, 'AI unavailable'):
            ctl.run()
        ctl.preflight.assert_called_once()
        ctl.ai_preflight.assert_called_once()
        ctl.scrape.assert_not_called()

    def test_failed_scraper_never_advances_to_review(self):
        ctl = self.controller()
        ctl.project = self.root
        ctl.python = self.root / ".venv/bin/python"
        ctl.state = {'stage': 'SCRAPE_PENDING', 'before_cycles': ['old']}
        ctl.probe = Mock(side_effect=[{'scraper_busy': False}, {'scraper_busy': False,
            'cycles': [{'id': 'old'}, {'id': 'new', 'status': 'In Progress'}]}])
        ctl.command = Mock(return_value=(1, self.root / 'log'))
        with self.assertRaises(c.Blocked):
            ctl.scrape()
        self.assertEqual(ctl.state['stage'], 'SCRAPING')






    def test_codex_configuration_pins_requested_model_and_effort(self):
        ctl = self.controller()
        ctl.codex = '/codex'
        log = self.root / 'events'
        log.write_text('{"type":"turn.completed"}\n')
        ctl.command = Mock(return_value=(0, log))
        ctl.codex_command('test', 'test')
        argv = ctl.command.call_args.args[0]
        self.assertEqual(argv[argv.index('-m') + 1], 'gpt-5.6-luna')
        self.assertIn('model_reasoning_effort="medium"', argv)
        self.assertIn('read-only', argv)
        self.assertNotIn('--dangerously-bypass-approvals-and-sandbox', argv)

    def test_new_external_cycle_after_preflight_blocks_fresh_launch(self):
        ctl = self.controller()
        ctl.state = {'stage': 'SCRAPE_PENDING', 'before_cycles': ['old']}
        ctl.probe = Mock(return_value={'scraper_busy': False, 'cycles': [{'id': 'old'}, {'id': 'external'}]})
        ctl.command = Mock()
        with self.assertRaises(c.Blocked):
            ctl.scrape()
        ctl.command.assert_not_called()

    def test_pending_uploads_prevent_review_after_bounded_retries(self):
        ctl = self.controller()
        ctl.state = {'stage': 'PUBLISHING', 'cycle_id': 'new'}
        ctl.probe = Mock(return_value={'scraper_busy': False, 'cycles': [{'id': 'new', 'status': 'Complete'}]})
        ctl.helper = Mock(return_value=dict(configured_backend='sqlite', ready=True,
                                           pending_cells=2, pending_rows=2, last_error='', conflicts=4))
        with patch.object(c.time, 'sleep'), self.assertRaises(c.Blocked):
            ctl.publish_gate()
        self.assertEqual(ctl.state['stage'], 'PUBLISHING')
        self.assertEqual(ctl.helper.call_count, 5)

    def test_resolved_uploads_allow_review_and_preserve_conflict_report(self):
        ctl = self.controller()
        ctl.state = {'stage': 'PUBLISHING', 'cycle_id': 'new'}
        ctl.probe = Mock(return_value={'scraper_busy': False, 'cycles': [{'id': 'new', 'status': 'Complete'}]})
        good = dict(configured_backend='sqlite', ready=True, pending_cells=0,
                    pending_rows=0, last_error='', conflicts=4)
        ctl.helper = Mock(side_effect=[{**good, 'pending_cells': 1}, {}, good])
        with patch.object(c.time, 'sleep'):
            ctl.publish_gate()
        self.assertEqual(ctl.state['stage'], 'REVIEWING')
        self.assertEqual(ctl.state['scrape_publication']['conflicts'], 4)

    def proof(self):
        return {'run': {'run_id': 'owned-run', 'stage': 1, 'state': 'drained'},
                'started_at': 101,
                'checkpoint': {'run_id': 'owned-run', 'run': {'state': 'drained'},
                    'passes': {'1': {'ready': 0, 'claimed': 0, 'pending_writeback': 0,
                                     'pending_publication': 0, 'upstream_active': [],
                                     'conflicts': 0, 'deferred': 0, 'publication': {}}}}}

    def test_handoff_tells_ai_to_read_live_prompt_and_manage_review(self):
        ctl = self.controller()
        prompt = ctl.handoff_prompt()
        self.assertIn('Read "AI Prompt" in my Google Drive and do a FIRST PASS', prompt)
        self.assertIn(c.PROMPT_ID, prompt)
        self.assertIn('GPT-5.6 Luna with medium reasoning', prompt)
        self.assertIn('You manage the review yourself', prompt)
        self.assertIn('immediately before starting or resuming', prompt)
        self.assertNotIn('<claimed_titles>', prompt)
        self.assertFalse(hasattr(ctl, 'assess'))

    def test_agent_launch_is_one_persistent_task_with_google_tools(self):
        ctl = self.controller(); ctl.codex = '/codex'
        argv = ctl.agent_argv(self.root/'result', self.root/'schema')
        self.assertEqual(argv[argv.index('-m')+1], 'gpt-5.6-luna')
        self.assertIn('model_reasoning_effort="medium"', argv)
        self.assertIn('sandbox_mode="workspace-write"', argv)
        self.assertNotIn('--ignore-user-config', argv)
        self.assertNotIn('--ephemeral', argv)
        self.assertNotIn('--dangerously-bypass-approvals-and-sandbox', argv)

    def test_resume_uses_exact_saved_codex_session(self):
        ctl = self.controller(); ctl.codex='/codex'
        argv = ctl.agent_argv(self.root/'result', self.root/'schema', 'exact-session')
        self.assertIn('resume', argv)
        self.assertEqual(argv[-2:], ['exact-session', '-'])
        self.assertNotIn('--last', argv)
        resume_options = argv[argv.index('resume')+1:]
        for setting in ('sandbox_mode="workspace-write"',
                        'sandbox_workspace_write.network_access=true',
                        'approval_policy="never"', 'model_reasoning_effort="medium"'):
            self.assertIn(setting, resume_options)

    def test_session_recovery_refuses_ambiguous_logs(self):
        self.assertEqual(c.session_id([{'type':'thread.started','thread_id':'one'}]), 'one')
        for events in ([], [{'type':'thread.started','thread_id':i} for i in ('one','two')]):
            with self.assertRaises(c.Blocked): c.session_id(events)

    def test_ai_claim_of_completion_requires_runtime_proof(self):
        result={'state':'DRAINED','run_id':'owned-run','summary':'Finished'}
        owner={'workflow_id':'fixture-workflow','run_id':'owned-run'}
        self.assertEqual(c.verify_completion(result,owner,self.proof(),'fixture-workflow',100), 'DRAINED')
        for key in ('ready','claimed','pending_writeback','pending_publication'):
            proof=self.proof(); proof['checkpoint']['passes']['1'][key]=1
            with self.assertRaises(c.Blocked):
                c.verify_completion(result,owner,proof,'fixture-workflow',100)
        proof=self.proof(); proof['run']['state']='active'
        with self.assertRaises(c.Blocked): c.verify_completion(result,owner,proof,'fixture-workflow',100)

    def test_old_or_wrong_worker_cannot_supply_completion(self):
        result={'state':'DRAINED','run_id':'owned-run','summary':'Finished'}
        owner={'workflow_id':'fixture-workflow','run_id':'owned-run'}
        with self.assertRaises(c.Blocked): c.verify_completion(result,owner,self.proof(),'other-workflow',100)
        with self.assertRaises(c.Blocked): c.verify_completion(result,owner,self.proof(),'fixture-workflow',102)

    def test_exceptions_must_be_reported(self):
        result={'state':'DRAINED','run_id':'owned-run','summary':'Finished'}
        owner={'workflow_id':'fixture-workflow','run_id':'owned-run'}
        proof=self.proof(); proof['checkpoint']['passes']['1']['conflicts']=1
        with self.assertRaises(c.Blocked): c.verify_completion(result,owner,proof,'fixture-workflow',100)
        result['state']='DRAINED_WITH_EXCEPTIONS'
        self.assertEqual(c.verify_completion(result,owner,proof,'fixture-workflow',100), result['state'])

    def test_review_launches_ai_once_and_checks_proof_without_python_batches(self):
        ctl=self.controller(); ctl.codex='/codex'; ctl.python=Path('/python')
        ctl.args.review_timeout=60
        ctl.state={'stage':'REVIEWING','workflow_id':'fixture-workflow','agent_started_at':100}
        prompt_text='FIRST PASS RESCUE PASS '+('policy '*300)
        def command(argv,name,**kwargs):
            if name=='codex-first-pass':
                response=Path(argv[argv.index('-o')+1])
                c.atomic(response,{'state':'DRAINED','run_id':'owned-run','summary':'Finished'})
                c.atomic(ctl.work/'review-owner.json',{'workflow_id':'fixture-workflow','run_id':'owned-run'})
                events=[{'type':'thread.started','thread_id':'session-1'},
                    {'type':'item.completed','item':{'type':'mcp_tool_call','status':'completed',
                        'tool':'google_drive.get_document','result':{'structured_content':{
                            'documentId':c.PROMPT_ID,'body':{'content':[{'textRun':{'content':prompt_text}}]}}}}},
                    {'type':'turn.completed'}]
                kwargs['fixed_output'].write_text('\n'.join(json.dumps(e) for e in events))
                return 0,kwargs['fixed_output']
            self.assertEqual(name,'verify-ai-finish')
            path=ctl.work/'proof.json';c.atomic(path,self.proof());return 0,path
        ctl.command=Mock(side_effect=command)
        ctl.review_command=Mock(side_effect=AssertionError('Python must not drive review batches'))
        ctl.review()
        self.assertEqual(ctl.state['status'],'DRAINED')
        self.assertEqual(ctl.state['codex_session_id'],'session-1')
        self.assertEqual(ctl.command.call_count,2)
        ctl.review_command.assert_not_called()


if __name__ == '__main__':
    unittest.main()
