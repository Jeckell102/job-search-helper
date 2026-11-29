import json
import sqlite3

from sheet_wrapper_pickup import engineering_attempt_summary, prior_engineering_attempt


def test_ordinary_retry_uses_test_evidence_and_respects_pauses(monkeypatch):
    task = {'id': 'old', 'status': 'PAUSED_TEST_FAILURE', 'reason': 'Verification failed',
            'integration': {'work_order': 'successfactors-ats-job-path-v1'}, 'calls': 1,
            'stop_requested': False, 'inference_session_open': False}
    row = {'company_id': 'COMP-0573', 'source_revision': 'revision',
           'evidence_code': 'successfactors_ats_listing_range_missing', 'observed_failure': {'category': 'pagination_regression'}}
    with sqlite3.connect(':memory:') as db:
        db.executescript('CREATE TABLE tasks(id,state);CREATE TABLE repair_intake(company_id,source_revision,task_id);'
                         'CREATE TABLE receipts(id,task,name,result);'
                         'CREATE TABLE inference_receipts(task,status);')
        db.execute('INSERT INTO tasks VALUES (?,?)', ('old', json.dumps(task)))
        db.execute('INSERT INTO repair_intake VALUES (?,?,?)', ('COMP-0573','revision','old'))
        result = {'result': {'exit_code': 1, 'output': 'FAILED tests/test_company.py::test_page'}}
        db.execute("INSERT INTO receipts VALUES (1,'old','acceptance_test',?)", (json.dumps(result),))
        monkeypatch.setenv('WRAPPER_WORKFLOW_REPAIR_PILOT','ordinary')
        assert not prior_engineering_attempt(db, row)
        assert engineering_attempt_summary(db, task)['last_test']['failed_tests'] == ['FAILED tests/test_company.py::test_page']
        assert prior_engineering_attempt(db, dict(row, observed_failure=None))
        db.execute("INSERT INTO receipts VALUES (2,'old','code_edit',NULL)")
        assert prior_engineering_attempt(db, row)
        db.execute('DELETE FROM receipts WHERE id=2')
        db.execute("INSERT INTO inference_receipts VALUES ('old','UNCERTAIN')")
        assert prior_engineering_attempt(db, row)
        db.execute("UPDATE inference_receipts SET status='COMPLETED'")
        assert not prior_engineering_attempt(db, row)
        db.execute('UPDATE tasks SET state=?', (json.dumps(dict(task, calls=0, stop_requested=True)),))
        assert prior_engineering_attempt(db, row)
