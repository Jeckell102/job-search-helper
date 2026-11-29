"""Bind an independently qualified ordinary wrapper to its original scrape and fresh retry."""
from hashlib import sha256
from contextlib import nullcontext
from pathlib import Path

from job_search_helper.integration_release import (
    canonical_manifest, config_tree_digest, dependency_manifest_digest, digest, metadata, source_tree_digest,
)
from job_search_helper.qualified_release_owner import release_and_continue_qualified
from job_search_helper.wrapper_handoff import wrapper_request_facts


def original_request_id(candidate, cycle, company):
    """Reopen the same terminal failure that created the registered task."""
    facts = wrapper_request_facts(cycle, company)
    if not facts or facts != candidate['request']:
        raise ValueError('The ordinary scrape failure changed before release.')
    # Matches the identity used by the normal scrape outcome producer.
    return cycle.get('start_request_id') or cycle['id']


def measure_runtime(root, candidate, failed_request_id, *, runtime_root=None):
    """Same readback for the qualification owner and the installed verifier."""
    root = Path(root)
    runtime_root = root if runtime_root is None else Path(runtime_root)
    changed = candidate['after']
    if not changed or set(changed) != set(candidate['before']) or set(changed) != set(candidate['source_bytes']):
        raise ValueError('The reviewed candidate file set is incomplete.')
    files = {}
    for name, expected in sorted(changed.items()):
        path = Path(name)
        if (path.parent.as_posix() != 'src/job_search_helper' or path.suffix != '.py'
                or path.as_posix() != name or not path.stem.isidentifier()):
            raise ValueError('Ordinary wrapper release requires reviewed application source.')
        data = candidate['source_bytes'][name]
        measured = metadata(root / name)
        if sha256(data).hexdigest() != expected or measured['sha256'] != expected:
            raise ValueError('Wrapper bytes differ from the exact tested draft.')
        compile(data, name, 'exec', dont_inherit=True)
        files[name] = measured
    return {
        'schema': 'ordinary-wrapper-runtime-verification-v1', 'result': 'PASS',
        'task_id': candidate['task_id'], 'request': candidate['request'], 'failed_request_id': failed_request_id,
        'verification_sha256': digest(candidate['verification']),
        'before': candidate['before'], 'files': files,
        'source_manifest_sha256': source_tree_digest(root), 'config_sha256': config_tree_digest(runtime_root),
        'dependency_manifest_sha256': dependency_manifest_digest(runtime_root),
    }


def release_candidate(project_root, candidate_root, database, record_root, manifest, *, candidate,
                      read_origin, approval_path, approval_fd, owner_identity, approval_sha256, action_guard=nullcontext, background=False):
    """Internal host entry with host-owned origin reader, verified candidate and independent approval."""
    manifest = canonical_manifest(manifest)
    company_id = candidate['request']['company_id']
    failed_id = original_request_id(candidate, *read_origin(candidate['request']['cycle_id'], company_id))
    if (manifest['failed_request_id'] != failed_id or manifest['company_id'] != company_id
            or manifest['source_revision'] != candidate['request']['source_revision']
            or set(manifest['files']) != set(candidate['after'])):
        raise ValueError('Qualified release differs from the ordinary failure or changed file set.')
    for name, binding in manifest['files'].items():
        before = binding['before']
        if ((before['sha256'] if before else None) != candidate['before'][name]
                or binding['after']['sha256'] != candidate['after'][name]):
            raise ValueError('Qualified release differs from the reviewed wrapper edit.')

    def verify(root, exact):
        measured = measure_runtime(root, candidate, failed_id, runtime_root=project_root)
        if (digest(measured) != exact['validation_receipt_sha256']
                or measured['files'] != {k: v['after'] for k, v in exact['files'].items()}
                or any(measured[k] != exact[k] for k in
                       ('source_manifest_sha256', 'config_sha256', 'dependency_manifest_sha256'))):
            raise ValueError('Runtime differs from the independently qualified ordinary wrapper.')
        return measured

    def current_revision(cid):
        if cid != company_id or original_request_id(candidate, *read_origin(
                candidate['request']['cycle_id'], cid)) != failed_id:
            raise ValueError('Original ordinary request no longer matches.')
        return candidate['request']['source_revision']

    verify(candidate_root, manifest)
    return release_and_continue_qualified(
        project_root, candidate_root, database, record_root, manifest,
        approval_path=approval_path, approval_fd=approval_fd, owner_identity=owner_identity,
        approval_sha256=approval_sha256, source_only=True, action_guard=action_guard, background=background, current_source_revision=current_revision,
        dependency_digest=lambda: dependency_manifest_digest(project_root), verify=verify,
    )


def read_origin(cycle_id, company_id):
    """Installation requires the current, unclaimed local marker from the original cycle."""
    from contextlib import closing
    from job_search_helper import cli
    from job_search_helper.engine import State
    from job_search_helper.wrapper_handoff import wrapper_marker

    cli.load_environment(cli.PROJECT_ROOT / '.env')
    if cli.storage_backend() != 'sqlite':
        raise ValueError('Ordinary release requires the local SQLite authority.')
    with (closing(cli.get_repository(write=False)) as repository,
          closing(State(cli.state_path(), readonly=True)) as state):
        matches = repository.matches('Companies', {'Company ID': company_id})
        cycle = state.cycle(cycle_id)
        if len(matches) != 1 or not cycle or cycle.get('id') != cycle_id:
            raise ValueError('Ordinary release lost its unique company or original cycle.')
        company = matches[0][1]
        if (company.get('Company ID') != company_id or company.get('Active Cycle ID') != cycle_id
                or company.get('Next Action') != wrapper_marker(cycle_id)
                or not wrapper_request_facts(cycle, company)):
            raise ValueError('The original ordinary wrapper marker has changed.')
        return cycle, company
