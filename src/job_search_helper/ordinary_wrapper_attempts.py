"""Read ordinary engineering attempts and schedule successors from settled receipts."""
import hashlib
import json
from pathlib import Path
import re
import time

from job_search_helper.wrapper_handoff import _ordinary_failure_request


def attempt_key(request, number):
    fields = [request[k] for k in ('company_id', 'source_revision', 'failure_fingerprint')]
    digest = hashlib.sha256(json.dumps(fields).encode()).hexdigest()
    prefix = '' if number == 1 else 'successor:' if number == 2 else f'attempt:{number}:'
    return f'ordinary_wrapper_request:{prefix}{digest}'


def _lineage(db, request):
    attempts = []
    while True:
        key = attempt_key(request, len(attempts) + 1)
        row = db.execute("""SELECT t.id,t.state FROM settings s LEFT JOIN tasks t
            ON t.id=json_extract(s.value,'$') WHERE s.key=?""", (key,)).fetchone()
        if row is None:
            return attempts, key
        if row[1] is None:
            raise ValueError('Ordinary wrapper registry points to a missing task.')
        state = json.loads(row[1])
        original = state.get('sheet_wrapper_request')
        if (state.get('id') != row[0] or not _ordinary_failure_request(original)
                or any(original[k] != request[k] for k in original if k != 'cycle_id')
                or state.get('ordinary_wrapper_predecessor') != (attempts[-1]['id'] if attempts else None)):
            raise ValueError('Ordinary wrapper attempt lineage differs from its registered failure.')
        attempts.append(state)


def unsettled(db, owner):
    return bool(db.execute('SELECT 1 FROM receipts WHERE task=? AND result IS NULL LIMIT 1', (owner,)).fetchone()
                or db.execute("""SELECT 1 FROM inference_receipts WHERE task=?
                    AND status IN ('DISPATCHING','UNCERTAIN') LIMIT 1""", (owner,)).fetchone())


def planned_public_edit(db, task):
    """Identify an inspect checkpoint mislabelled blocked after a host-verified employer read."""
    checkpoint = task.get('checkpoint') or {}
    integration = task.get('integration') or {}
    plan = (task.get('workflow') or {}).get('plan') or {}
    action = checkpoint.get('next_action', '')
    if (task.get('phase') != 'inspect' or checkpoint.get('outcome') != 'blocked'
            or not task.get('reason', '').startswith('Worker blocked: ')
            or plan.get('remaining') != [] or plan.get('next') is not None
            or integration.get('company_id') != task['sheet_wrapper_request']['company_id']
            or not re.match(r'(?i)^(edit|modify|update|implement|patch|add|fix)\b', action)
            or not any(path in action for path in (task.get('edit_scope') or {}).get('paths', []))
            or not any(test in action for test in integration.get('tests', []))):
        return []
    url = integration.get('configured_url')
    selected = next((s for s in plan.get('sources', []) if s.get('url') == url), {})
    targets = (task.get('evidence_requirements') or {}).get('source_targets', [])
    target = next((t for t in targets if t.get('url') == url), {})
    terms = target.get('identity_terms') or []
    latest = db.execute("""SELECT MAX(id) FROM receipts WHERE task=? AND phase='inspect'
        AND name IN ('web_read','rendered_web_read') AND json_extract(arguments,'$.url')=?""", (task['id'], url)).fetchone()[0]
    for rid in reversed(selected.get('receipt_ids', [])):
        if rid != latest:
            continue
        row = db.execute("""SELECT arguments,result FROM receipts WHERE id=? AND task=? AND phase='inspect'
            AND name IN ('web_read','rendered_web_read') AND result IS NOT NULL""", (rid, task['id'])).fetchone()
        if not row:
            continue
        args, result = map(json.loads, row)
        page = result.get('result') or {}
        title = str(page.get('title') or '')
        body = title + ' ' + str(page.get('text') or '')
        if (result.get('ok') is not True or args.get('url') != url or page.get('url') != url
                or type(page.get('status')) is not int or not 200 <= page['status'] < 300
                or not terms or not any(str(term).casefold() in body.casefold() for term in terms)
                or re.search(r'(?i)captcha|access denied|just a moment|verify (?:that )?you are human|sign in required', body)
                or not any(isinstance(link, dict) and link.get('url') and
                           re.search(r'(?i)jobs?|positions?|careers?', str(link.get('text') or ''))
                           for link in page.get('links', []))):
            continue
        return [rid]
    return []


def retry_after(db, task, number):
    """Return a due time only for a settled automatic failure on an owned draft."""
    request = task['sheet_wrapper_request']
    reason = task.get('reason', '')
    status = task.get('status')
    if (task.get('mode') != 'develop' or task.get('workflow_version') != 2
            or task.get('isolated_workspace') is not True or task.get('campaign_id') is not None
            or task.get('stop_requested') is not False or task.get('inference_session_open') is not False
            or task.get('integration', {}).get('work_order') !=
            f"ordinary-wrapper/{request['category']}/{request['evidence_code']}"):
        return None
    engineering_failure = status in {'PAUSED_TEST_FAILURE', 'PAUSED_BUDGET', 'PAUSED_ERROR', 'PAUSED_NO_PROGRESS'}
    details = ' '.join(str(value) for value in (reason, (task.get('checkpoint') or {}).get('summary'),
                                                  (task.get('checkpoint') or {}).get('next_action')))
    if re.search(r'(?i)\b(captcha|challenge page|human verification|verify (?:you are|you.re) human|'
                 r'login required|requires? (?:a )?login|sign.in required|authentication required|'
                 r'forbidden|access denied|unauthorized|(?:HTTP )?40[13]|'
                 r'operator (?:hold|pause|stop)|stop.required)\b', details):
        return None
    if status == 'PAUSED_BLOCKED':
        engineering_failure = reason in {
            'The focused implementation turn produced no verified source change.',
            'The single continuation returned no acceptable target edit.',
            'Worker blocked: Repeated actions added no source coverage or changes.; '
            'next: Inspect the saved work plan and missing evidence.',
        } or bool(planned_public_edit(db, task))
    if not engineering_failure:
        return None
    owner = task['id']
    if unsettled(db, owner):
        return None
    last_tool, = db.execute('SELECT MAX(created) FROM receipts WHERE task=?', (owner,)).fetchone()
    last_inference, = db.execute("""SELECT MAX(json_extract(data,'$.finished'))
        FROM inference_receipts WHERE task=?""", (owner,)).fetchone()
    if last_tool is None and last_inference is None:
        return None
    last_action = max(last_tool or 0, last_inference or 0, task.get('activated_at') or 0)
    return last_action + min(3600, 60 * 2 ** min(6, number - 1))


def closed_validation_observation(db, task):
    """Find a finished negative check with no saved release, retry or active check."""
    from job_search_helper.workflow_repair import _read_object

    if (task.get('status') != 'AWAITING_LIVE_VALIDATION' or task.get('stop_requested') is not False
            or task.get('inference_session_open') is not False or not re.fullmatch(r'WRAP-[a-f0-9]{10}', task['id'])
            or unsettled(db, task['id'])):
        return None
    _, _, path = db.execute("PRAGMA database_list").fetchone()
    if not path:
        return None
    task_dir = Path(path).parent / task['id']
    rounds = [c['round'] for c in task.get('sheet_verification_corrections', []) if c.get('public_defect')]
    current = 'ordinary-release' if not rounds else f'ordinary-release-correction-{rounds[-1]}'
    observed = None
    for folder in task_dir.glob('ordinary-release*'):
        if (task_dir.is_symlink() or folder.is_symlink() or not folder.is_dir()
                or any((folder / name).exists() for name in ('manifest.json', 'public-validation.json'))):
            return None
        report = _read_object(folder / 'status.json')
        if (not report or report.get('state') != 'PUBLIC_VALIDATION_HELD' or report.get('transport_retryable')
                or report.get('company_id') != task['sheet_wrapper_request']['company_id']
                or report.get('task_id') != task['id'] or report.get('release_id') or report.get('attempt_id')):
            return None
        if folder.name == current:
            reason = report.get('reason', '')
            if (reason == 'Classic board result range or total changed.'
                    or re.fullmatch(r'Independent [^\n]{1,100} full-inventory fixture failed\.', reason)):
                observed = reason
    return observed


def registration(db, request, *, wait_for_cooldown=True, now=None):
    attempts, key = _lineage(db, request)
    if not attempts:
        return None, key, None
    latest = attempts[-1]
    if latest['sheet_wrapper_request'] != request:
        for previous in reversed(attempts[:-1]):
            if previous['sheet_wrapper_request'] == request:
                return previous, attempt_key(request, attempts.index(previous) + 1), None
    changed_cycle = latest['sheet_wrapper_request'] != request
    # A later scrape independently reproduced this failure. A closed negative
    # observation with no release can inform a new isolated investigation.
    if changed_cycle and closed_validation_observation(db, latest) is not None:
        return None, key, latest
    clean_pause = latest.get('reason') in {
        'Service stopped at a safe action boundary.', 'Stopped at a safe action boundary.'}
    prepared = latest.get('reason') == 'Fresh ordinary wrapper request prepared for first pilot activation.'
    # A newer verified marker can supersede a never-started draft or a cleanly
    # checkpointed task. A later read of the old request still finds its owner.
    if (changed_cycle and latest.get('status') == 'PAUSED' and latest.get('stop_requested') is False
            and not latest.get('inference_session_open')
            and ((prepared and latest.get('activated_at') is None) or clean_pause)
            and not unsettled(db, latest['id'])):
        return None, key, latest
    due = retry_after(db, latest, len(attempts))
    if due is not None and (not wait_for_cooldown or (time.time() if now is None else now) >= due):
        return None, key, latest
    return latest, attempt_key(request, len(attempts)), None


def attempt_feedback(db, task):
    """Supply checkpoint and exact receipt references without copying an old candidate."""
    data = {'task_id': task['id'], 'status': task['status'], 'reason': task['reason'][:500],
            'checkpoint': {k: str((task.get('checkpoint') or {}).get(k, ''))[:700]
                           for k in ('summary', 'next_action')}, 'receipts': []}
    if task.get('status') == 'PAUSED_BLOCKED':
        public_receipts = planned_public_edit(db, task)
        if public_receipts:
            data['public_source_receipt_ids'] = public_receipts
    observation = closed_validation_observation(db, task)
    if observation:
        data['prior_validation_observation'] = observation
    for receipt_id, name, args, raw in db.execute("""SELECT id,name,arguments,result FROM receipts
        WHERE task=? AND name IN ('code_test','acceptance_test','code_edit','code_create','code_diff')
        AND result IS NOT NULL ORDER BY id DESC LIMIT 8""", (task['id'],)):
        result = json.loads(raw)
        detail = result.get('result') or {}
        if not isinstance(detail, dict):
            continue
        row = {'id': receipt_id, 'tool': name, 'ok': result.get('ok')}
        if name in ('code_test', 'acceptance_test'):
            row.update(exit_code=detail.get('exit_code'), output=str(detail.get('output', ''))[-900:])
        elif name in ('code_edit', 'code_create'):
            row.update(path=json.loads(args).get('path'), error=str(result.get('error') or '')[:240])
        elif name == 'code_diff':
            row.update(candidate_manifest=result.get('source_manifest_sha256'))
        data['receipts'].append(row)
    return data
