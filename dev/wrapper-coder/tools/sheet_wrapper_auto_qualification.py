"""Independent qualification of a single reviewed SuccessFactors dispatch edit."""

import ast
from contextlib import closing, contextmanager
import ctypes
from dataclasses import dataclass
import errno
from hashlib import sha256
import os
from pathlib import Path
import re
from urllib.parse import urlsplit
from uuid import uuid4

from amphenol_retry_completion import RetryReleaseApproval
from job_search_helper import private_file_custody as custody
from job_search_helper.company_events import source_revision
from job_search_helper.integration_release import (
    _verify_inputs, _verify_projected_release, canonical_manifest, dependency_manifest_digest,
    digest, metadata, source_tree_digest,
)
from job_search_helper.wrapper_handoff import CYCLE_ID, WRAPPER_CATEGORIES, wrapper_request_facts
from sheet_classic_provider import CAPABILITY, MAX_JOBS as CLASSIC_MAX_JOBS, MODE
from sheet_modern_provider import (CAPABILITY as MODERN_CAPABILITY, EVIDENCE as MODERN_EVIDENCE,
                                   MAX_JOBS as MODERN_MAX_JOBS)
from sheet_provider_profile import (
    KRONES, URL as KRONES_URL, VICOR, VICOR_ATS, VICOR_NAME, VICOR_SEARCH, VICOR_SOURCE,
    qualified_paths, qualify_ordinary, standing_assignment,
)
import sheet_tennant_provider as tennant
from sheet_wrapper_release import read_origin


POLICY_ENV = 'WRAPPER_TENNANT_AUTO_QUALIFICATION_POLICY_SHA256'
POLICY_NAME = 'tennant-auto-qualification.json'
POLICY_SCHEMA = 'tennant-auto-qualification-enrollment-v1'
GROUP_ENV = 'WRAPPER_SUCCESSFACTORS_AUTO_QUALIFICATION_POLICY_SHA256'
GROUP_NAME = 'successfactors-auto-qualification.json'
GROUP_SCHEMA = 'successfactors-auto-qualification-enrollment-v1'
PROVIDER_ENV = 'WRAPPER_PROVIDER_AUTO_QUALIFICATION_POLICY_SHA256'
PROVIDER_NAME = 'provider-auto-qualification.json'
PROVIDER_SCHEMA = 'provider-auto-qualification-enrollment-v1'
WORKFLOW_MODE_ENV = 'WRAPPER_WORKFLOW_REPAIR_PILOT'
DIRECTORY = '.state/ordinary-wrapper-auto-qualification'
REVIEWED_TOOLS = (
    'coding_sandbox.py', 'host_server.py', 'ordinary_first_edit.py', 'sheet_breezy_dispatch.py',
    'sheet_breezy_provider.py', 'sheet_provider_profile.py', 'sheet_tennant_provider.py',
    'sheet_wrapper_activation.py', 'sheet_wrapper_auto_qualification.py', 'sheet_wrapper_candidate.py',
    'sheet_wrapper_freeze.py', 'sheet_wrapper_pickup.py', 'sheet_wrapper_release.py',
    'sheet_wrapper_rows.py', 'sheet_wrapper_supervision.py',
)
GROUP_REVIEWED_TOOLS = REVIEWED_TOOLS + (
    'sheet_vicor_regression.py', 'sheet_wrapper_baseline.py', 'coordinator.py', 'vicor_correction.py',
)
PROVIDER_REVIEWED_TOOLS = GROUP_REVIEWED_TOOLS + (
    'sheet_classic_provider.py', 'sheet_classic_regression.py', 'classic_wrapper_correction.py',
    'sheet_modern_provider.py', 'sheet_modern_regression.py', 'ordinary_validation_retry.py',
    'ordinary_validation_lane.py', 'between_scrape_repairs.py', 'repair_companion.py', 'ordinary_wrapper_attempts.py', 'stale_wrapper_candidate.py',
)
PROVIDER_RUNTIME = ('src/job_search_helper/successfactors.py', 'src/job_search_helper/discovery.py')
REQUEST_FIELDS = frozenset({'cycle_id', 'company_id', 'source_revision', 'category',
                            'failure_fingerprint', 'evidence_code'})
DISPATCHER, = tennant.FIELDS


@dataclass(frozen=True)
class _Profile:
    company_id: str
    name: str
    source: str
    board: str
    max_jobs: int
    ats: str = 'SuccessFactors'
    capability: str | None = None

    def accepts(self, request):
        revision = source_revision({'Company ID': self.company_id, 'Company Status': 'Active',
                                    'Official Careers URL': self.source, 'ATS / Source': self.ats})
        fingerprint = digest([self.company_id, revision, self.source, tennant.CATEGORY, tennant.EVIDENCE])
        return (request['source_revision'] == revision and request['category'] == tennant.CATEGORY
                and request['evidence_code'] == tennant.EVIDENCE and request['failure_fingerprint'] == fingerprint)


TENNANT_PROFILE = _Profile(tennant.COMPANY, tennant.NAME, tennant.SOURCE, tennant.SEARCH, tennant.MAX_JOBS)
KRONES_PROFILE = _Profile(KRONES, 'Krones', KRONES_URL, KRONES_URL, 25)
VICOR_PROFILE = _Profile(VICOR, VICOR_NAME, VICOR_SOURCE, VICOR_SEARCH, tennant.MAX_JOBS, VICOR_ATS)
_PROFILES = {profile.company_id: profile for profile in (TENNANT_PROFILE, KRONES_PROFILE, VICOR_PROFILE)}


def _request_profile(request):
    if not _request_shape(request):
        return None
    profile = _PROFILES.get(request['company_id'])
    if profile is not None and profile.accepts(request):
        return profile


def _request_shape(request):
    return (isinstance(request, dict) and set(request) == REQUEST_FIELDS
            and all(isinstance(value, str) for value in request.values())
            and CYCLE_ID.fullmatch(request['cycle_id']) is not None
            and re.fullmatch(r'COMP-[0-9]{4,12}', request['company_id']) is not None
            and request['category'] in WRAPPER_CATEGORIES
            and re.fullmatch(r'[a-z][a-z0-9_]{0,95}', request['evidence_code']) is not None
            and all(re.fullmatch(r'[0-9a-f]{64}', request[key]) for key in ('source_revision', 'failure_fingerprint')))


def _board_is_unambiguous(profile):
    from job_search_helper import cli

    host = urlsplit(profile.board).hostname
    matches = []
    with closing(cli.get_repository(write=False)) as local:
        for company in local.read('Companies'):
            if str(company.get('Company Status', '')).strip().casefold() != 'active':
                continue
            source = company.get('Official Careers URL')
            if not isinstance(source, str):
                continue
            try:
                candidate_host = urlsplit(source).hostname
            except ValueError:
                continue
            if candidate_host and candidate_host.rstrip('.') == host:
                matches.append(company.get('Company ID'))
    return matches == [profile.company_id]


def _standing_profile(request):
    if not _request_shape(request):
        return None
    try:
        cycle, company = read_origin(request['cycle_id'], request['company_id'])
    except ValueError:
        return None
    if wrapper_request_facts(cycle, company) != request:
        return None
    assignment = standing_assignment(company, request)
    if assignment is None:
        return None
    capability = assignment['provider']
    max_jobs = MODERN_MAX_JOBS if capability == MODERN_CAPABILITY else CLASSIC_MAX_JOBS
    profile = _Profile(assignment['company_id'], assignment['company'], assignment['configured_url'],
                       assignment['listing_url'], max_jobs, assignment['dispatch_ats'], capability)
    return profile if _board_is_unambiguous(profile) else None


@dataclass(frozen=True)
class _Owner:
    path: Path
    fd: int
    identity: list
    stamp: tuple
    tools: str
    policy_name: str
    policy_env: str
    pin: str
    runtime: str | None


def reviewed_tools_sha256(*, group=False, provider=False):
    root = Path(__file__).resolve().parent
    names = PROVIDER_REVIEWED_TOOLS if provider else GROUP_REVIEWED_TOOLS if group else REVIEWED_TOOLS
    return digest({name: metadata(root / name) for name in names})


def matches_pilot(row, pilot_request):
    """Select the current workflow's exact request from an augmented Sheet row."""
    standing = os.environ.get(WORKFLOW_MODE_ENV) == MODE
    return ((_request_shape(pilot_request) if standing else _request_profile(pilot_request) is not None)
            and all(row.get(key) == value for key, value in pilot_request.items()))


def group_policy(identity, company_ids):
    """Build canonical JSON material for the host owner's explicit enrollment."""
    if (not isinstance(company_ids, (list, tuple)) or not company_ids
            or any(not isinstance(company_id, str) or company_id not in _PROFILES for company_id in company_ids)
            or len(set(company_ids)) != len(company_ids)):
        raise ValueError('Enrollment must name distinct reviewed SuccessFactors companies.')
    return {'schema': GROUP_SCHEMA, 'device': identity[0], 'inode': identity[1],
            'reviewed_tools_sha256': reviewed_tools_sha256(group=True), 'company_ids': sorted(company_ids)}


def _provider_runtime_sha256(project):
    return digest({name: metadata(Path(project) / name) for name in PROVIDER_RUNTIME})


def provider_policy(identity, capabilities, *, project):
    """Bind approved implementations, with no company-specific enrollments."""
    if not isinstance(capabilities, (list, tuple)) or list(capabilities) not in (
        [CAPABILITY], [MODERN_CAPABILITY], [CAPABILITY, MODERN_CAPABILITY]
    ):
        raise ValueError('Unreviewed provider qualification capability.')
    return {'schema': PROVIDER_SCHEMA, 'device': identity[0], 'inode': identity[1],
            'reviewed_tools_sha256': reviewed_tools_sha256(provider=True),
            'reviewed_runtime_sha256': _provider_runtime_sha256(project), 'capabilities': list(capabilities)}


@contextmanager
def _enrolled_owner(project, profile, *, group_required=False):
    mode = os.environ.get(WORKFLOW_MODE_ENV)
    standing, group = mode == MODE, mode == 'successfactors'
    if profile is None or (group_required and not group) or (not standing and not group and profile != TENNANT_PROFILE):
        yield None
        return
    if standing:
        policy_env, policy_name = PROVIDER_ENV, PROVIDER_NAME
    else:
        policy_env, policy_name = (GROUP_ENV, GROUP_NAME) if group else (POLICY_ENV, POLICY_NAME)
    configured = os.environ.get(policy_env)
    if configured is None:
        yield None
        return
    if not re.fullmatch('[0-9a-f]{64}', configured):
        raise ValueError('Automatic qualification has an invalid owner pin.')
    path = Path(project) / DIRECTORY
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        identity = custody.directory(os.fstat(fd))
        raw, _, stamp = custody.read_file(fd, policy_name, 4096)
        if standing:
            expected = provider_policy(identity, custody.decode(raw).get('capabilities'), project=project)
        elif group:
            expected = group_policy(identity, custody.decode(raw).get('company_ids'))
        else:
            expected = {'schema': POLICY_SCHEMA, 'device': identity[0], 'inode': identity[1],
                        'reviewed_tools_sha256': reviewed_tools_sha256()}
        if (custody.named_path_identity(path) != identity or sha256(raw).hexdigest() != configured
                or raw != custody.encode(expected)):
            raise ValueError('Qualification owner or reviewed tools changed.')
        if ((group and profile.company_id not in expected['company_ids'])
                or (standing and profile.capability not in expected['capabilities'])):
            yield None
            return
        owner = _Owner(path, fd, identity, stamp, expected['reviewed_tools_sha256'],
                       policy_name, policy_env, configured, expected.get('reviewed_runtime_sha256'))
        _check_owner(owner)
        yield owner
    finally:
        os.close(fd)


def _check_owner(owner):
    custody.named_file(owner.fd, owner.policy_name, owner.stamp)
    group = owner.policy_env == GROUP_ENV
    standing = owner.policy_env == PROVIDER_ENV
    mode = os.environ.get(WORKFLOW_MODE_ENV)
    if (custody.named_path_identity(owner.path) != owner.identity
            or custody.directory(os.fstat(owner.fd)) != owner.identity
            or reviewed_tools_sha256(group=group, provider=standing) != owner.tools
            or (standing and _provider_runtime_sha256(owner.path.parent.parent) != owner.runtime)
            or os.environ.get(owner.policy_env) != owner.pin
            or (mode == 'successfactors') != group or (mode == MODE) != standing):
        raise ValueError('Qualification owner or reviewed tools changed.')


def group_allows_request(project, request):
    """Check a saved exact request before the scoped host opens any Sheet pickup."""
    profile = _request_profile(request)
    if profile is None:
        return False
    with _enrolled_owner(project, profile, group_required=True) as owner:
        return owner is not None


def provider_allows_request(project, request):
    """Check provider enrollment and the exact current origin before an automatic release witness."""
    if os.environ.get(WORKFLOW_MODE_ENV) != MODE or not os.environ.get(PROVIDER_ENV):
        return False
    profile = _standing_profile(request)
    with _enrolled_owner(project, profile) as owner:
        return owner is not None


def _scope_and_origin(manifest, request, profile):
    cycle, company = read_origin(request['cycle_id'], profile.company_id)
    if (company.get('Company') != profile.name or company.get('Official Careers URL') != profile.source
            or wrapper_request_facts(cycle, company) != request
            or (profile.capability is not None and (standing_assignment(company, request) is None
                                                    or not _board_is_unambiguous(profile)))
            or manifest['company_id'] != profile.company_id
            or manifest['source_revision'] != request['source_revision']
            or manifest['failed_request_id'] != (cycle.get('start_request_id') or cycle['id'])
            or set(manifest['files']) != {DISPATCHER}
            or DISPATCHER not in qualified_paths(company, request).get(profile.ats.casefold(), ())):
        raise ValueError(f'{profile.name} automatic qualification lost its exact current ordinary failure.')
    return company


def _ast(node):
    return ast.dump(node, include_attributes=False)


def _dispatch(module):
    functions = [node for node in module.body
                 if isinstance(node, ast.FunctionDef) and node.name == '_fetch_inventory']
    if len(functions) != 1:
        raise ValueError('Expected one protected scraper dispatcher.')
    return functions[0].body


def _guarded_body(node, profile):
    guards = {
        'company_id': profile.company_id, 'company': profile.name,
        'careers_url': profile.source, 'ats': profile.ats,
    }
    if (not isinstance(node, ast.If) or node.orelse or not isinstance(node.test, ast.BoolOp)
            or not isinstance(node.test.op, ast.And) or len(node.test.values) != len(guards)):
        return None
    for check in node.test.values:
        if (not isinstance(check, ast.Compare) or len(check.ops) != 1
                or not isinstance(check.ops[0], ast.Eq) or not isinstance(check.left, ast.Name)
                or not isinstance(check.comparators[0], ast.Constant)
                or guards.pop(check.left.id, None) != check.comparators[0].value):
            return None
    if not guards:
        return node.body


def _classic_branch(node, profile):
    body = _guarded_body(node, profile)
    if body is None or len(body) not in (2, 3):
        return False
    imports = body[0]
    if (not isinstance(imports, ast.ImportFrom) or imports.module != 'successfactors' or imports.level != 1
            or sorted((alias.name, alias.asname or '') for alias in imports.names)
            != [('ClassicBoard', ''), ('fetch_classic', '')]):
        return False
    adaptive = ', adaptive=True' if profile.capability == CAPABILITY else ''
    classic = f'ClassicBoard({profile.company_id!r}, {profile.name!r}, {profile.source!r}{adaptive})'
    board = classic
    if len(body) == 3:
        assignment = body[1]
        if (not isinstance(assignment, ast.Assign) or len(assignment.targets) != 1
                or not isinstance(assignment.targets[0], ast.Name)
                or assignment.targets[0].id != 'board'
                or _ast(assignment.value) != _ast(ast.parse(classic, mode='eval').body)):
            return False
        board = 'board'
    expected = ast.parse(
        f'return fetch_classic({board}, careers_url, company_id, company, discovery_transport or transport)'
    ).body[0]
    return _ast(body[-1]) == _ast(expected)


def _tennant_branch(node):
    return _classic_branch(node, TENNANT_PROFILE)


def _fixed_route(node, profile, function, *, options=''):
    body = _guarded_body(node, profile)
    if body is None or len(body) != 2:
        return False
    allowed = ast.parse(
        f'from .successfactors import {function}\n'
        f'return {function}(careers_url, company_id, company, discovery_transport or transport{options})'
    ).body
    return all(_ast(actual) == _ast(expected) for actual, expected in zip(body, allowed))


def _verify_dispatch_delta(project, candidate_root, manifest, profile=TENNANT_PROFILE):
    """Prove the candidate can only route one literal source to the installed adapter."""
    _verify_inputs(project, candidate_root, manifest)
    _verify_projected_release(project, manifest)
    if (source_tree_digest(candidate_root) != manifest['source_manifest_sha256']
            or dependency_manifest_digest(project) != manifest['dependency_manifest_sha256']):
        raise ValueError('The frozen package or installed dependencies changed.')
    before_bytes = (project / DISPATCHER).read_bytes()
    after_bytes = (candidate_root / DISPATCHER).read_bytes()
    before = ast.parse(before_bytes)
    after = ast.parse(after_bytes)
    old, new = _dispatch(before), _dispatch(after)
    anchor = _ast(ast.parse("if company_id == 'COMP-0571' and company.casefold() == 'bosch rexroth': pass").body[0].test)
    sites = [index for index, node in enumerate(old) if isinstance(node, ast.If) and _ast(node.test) == anchor]
    if (len(sites) != 1 or any(_guarded_body(node, profile) is not None for node in old)
            or len(new) != len(old) + 1):
        raise ValueError(f'{profile.name} automatic qualification only covers the approved dispatcher insertion.')
    index, = sites
    branch = new[index]
    if profile == VICOR_PROFILE:
        allowed = _fixed_route(branch, profile, 'fetch_vicor')
    elif profile == KRONES_PROFILE:
        allowed = _fixed_route(branch, profile, '_fetch_board', options=', strict=True')
    elif profile.capability == MODERN_CAPABILITY:
        allowed = _fixed_route(branch, profile, 'fetch_modern')
    else:
        allowed = _classic_branch(branch, profile)
    if not allowed:
        raise ValueError(f'The model draft is outside {profile.name} automatic release policy.')
    del new[index]
    after_lines = after_bytes.splitlines(keepends=True)
    remaining = b''.join(after_lines[:branch.lineno - 1] + after_lines[branch.end_lineno:])
    if _ast(after) != _ast(before) or (profile != TENNANT_PROFILE and remaining != before_bytes):
        raise ValueError(f'The model draft contains edits beyond the approved {profile.name} dispatcher insertion.')
    _verify_inputs(project, candidate_root, manifest)


def _receipt(manifest, report, request, tools, profile):
    if (not isinstance(report, dict)
            or set(report) != {'company_id', 'board', 'count', 'cohort_sha256', 'stable_final_listing',
                       'manifest_sha256', 'ordinary_request_sha256'}
            or report['company_id'] != profile.company_id or report['board'] != profile.board
            or type(report['count']) is not int or not 0 < report['count'] <= profile.max_jobs
            or not isinstance(report['cohort_sha256'], str)
            or not re.fullmatch('[0-9a-f]{64}', report['cohort_sha256'])
            or report['stable_final_listing'] is not True or report['manifest_sha256'] != digest(manifest)
            or report['ordinary_request_sha256'] != digest(request)):
        raise ValueError(f'Incomplete {profile.name} live normal-dispatch evidence.')
    return custody.encode({'schema': 'integration-live-release-qualification-v1', 'result': 'PASS',
                           'evidence_class': 'live_normal_dispatch', 'release_qualification': True,
                           'manifest_sha256': digest(manifest), 'capture_manifest_sha256': digest(report),
                           'candidate_validation_sha256': manifest['validation_receipt_sha256'],
                           'reviewed_tools_sha256': tools})


def _seal(owner, name, raw):
    # A destination is append-only. Complete bytes are visible before a reader
    # can open the name, and an existing different approval is never replaced.
    fd = owner.fd
    temporary = '.qualification-' + uuid4().hex
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        _check_owner(owner)
        # The Linux no-replace rename is atomic and leaves a single-link
        # receipt, including after a crash between publication and readback.
        rename = ctypes.CDLL(None, use_errno=True).renameat2
        rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        rename.restype = ctypes.c_int
        if rename(fd, os.fsencode(temporary), fd, os.fsencode(name), 1) != 0:
            error = ctypes.get_errno()
            if error != errno.EEXIST:
                raise OSError(error, os.strerror(error))
    finally:
        try:
            os.unlink(temporary, dir_fd=fd)
        except FileNotFoundError:
            pass
    os.fsync(fd)
    saved, _, stamp = custody.read_file(fd, name, 16384)
    if saved != raw:
        raise ValueError('Another candidate qualification already uses this release identity.')
    custody.named_file(fd, name, stamp)
    _check_owner(owner)


def qualify_pilot(project, candidate_root, manifest, request, *, pilot_request):
    """Issue evidence only from this host's fresh live witness, never a saved report."""
    if not matches_pilot(request, pilot_request):
        return None
    if os.environ.get(WORKFLOW_MODE_ENV) == MODE:
        if not os.environ.get(PROVIDER_ENV):
            return None
        profile = _standing_profile(request)
    else:
        profile = _request_profile(request)
    with _enrolled_owner(project, profile) as owner:
        if owner is None:
            return None
        manifest = canonical_manifest(manifest)
        company = _scope_and_origin(manifest, request, profile)
        _verify_dispatch_delta(project, candidate_root, manifest, profile)
        report = qualify_ordinary(candidate_root, manifest, company, request,
                                  python=project / '.venv/bin/python',
                                  runner=Path(__file__).with_name('sheet_breezy_dispatch.py'))
        from ordinary_validation_lane import ACTIVE, commit_fence, witness_source_fence
        with witness_source_fence():
            _scope_and_origin(manifest, request, profile)
            _verify_dispatch_delta(project, candidate_root, manifest, profile)
            raw = _receipt(manifest, report, request, owner.tools, profile)
            with commit_fence():
                if ACTIVE.get():
                    from job_search_helper.integration_release import _write_json
                    _write_json(Path(candidate_root).parent / 'validation-observation.json',
                                {'manifest': manifest, 'report': report})
                _seal(owner, manifest['release_id'] + '.json', raw)
        return report


def read_pilot_approval(project, manifest, report, request, *, pilot_request):
    """Resolve an already-issued receipt while the original pilot is still admitted."""
    if not matches_pilot(request, pilot_request):
        return None
    standing = os.environ.get(WORKFLOW_MODE_ENV) == MODE
    if standing:
        # A completed retry child can take over the Companies marker. The private
        # sealed receipt already binds this request's witnessed report and manifest.
        board = report.get('board') if isinstance(report, dict) else None
        if not isinstance(board, str):
            return None
        modern = request['evidence_code'] == MODERN_EVIDENCE
        profile = _Profile(request['company_id'], request['company_id'], '', board,
                           MODERN_MAX_JOBS if modern else CLASSIC_MAX_JOBS,
                           capability=MODERN_CAPABILITY if modern else CAPABILITY)
    else:
        profile = _request_profile(request)
    with _enrolled_owner(project, profile) as owner:
        if owner is None:
            return None
        manifest = canonical_manifest(manifest)
        if (manifest['company_id'] != profile.company_id or manifest['source_revision'] != request['source_revision']
                or set(manifest['files']) != {DISPATCHER}):
            raise ValueError(f'{profile.name} automatic qualification cannot select a different release scope.')
        if not standing:
            _scope_and_origin(manifest, request, profile)
        name = manifest['release_id'] + '.json'
        try:
            raw, _, stamp = custody.read_file(owner.fd, name, 16384)
        except FileNotFoundError:
            return None
        if raw != _receipt(manifest, report, request, owner.tools, profile):
            raise ValueError('The automatic qualification receipt differs from this live observation.')
        custody.named_file(owner.fd, name, stamp)
        _check_owner(owner)
        return RetryReleaseApproval(manifest['release_id'], str(owner.path), *owner.identity, sha256(raw).hexdigest())
