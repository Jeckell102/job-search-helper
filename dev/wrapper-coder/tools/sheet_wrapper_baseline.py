"""Freeze the installed scraper and the selected provider tests for a draft wrapper."""

from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from coordinator_baseline import ROOT_INPUTS
from job_search_helper import integration_release as release


CLASSIC_TEST = 'tests/test_successfactors_ordinary.py'
MODERN_TEST = 'tests/test_successfactors_tiles_ordinary.py'


def _inputs(project, tests):
    if not tests or any(not re.fullmatch(r'tests/test_[a-z0-9_]+\.py', test) for test in tests):
        raise ValueError('Expected named scraper tests for the wrapper assignment.')
    areas = {Path(test).stem.removeprefix('test_') for test in tests}
    fixture_root = project / 'tests/fixtures'
    inputs = {name: project / name for name in (*ROOT_INPUTS, *tests, 'tests/test_discovery.py', 'tests/test_ats.py')}
    inputs.pop(CLASSIC_TEST, None)  # Materialized from the admitted provider identity below.
    inputs.pop(MODERN_TEST, None)
    sitemap_fixtures = Path(__file__).with_name('sitemap-regressions')
    for test_name, fixture in (
        ('tests/test_crown_sitemap.py', 'crown_inventory_regression.py'),
        ('tests/test_ats_sitemap_parser.py', 'ats_sitemap_regression.py'),
        ('tests/test_ats_job_path_examples.py', 'ats_job_path_regression.py'),
    ):
        if test_name in tests:
            inputs[test_name] = sitemap_fixtures / fixture
    if 'tests/test_ats_job_path_examples.py' in tests:
        inputs['tests/fixtures/ats_job_path_examples.json'] = sitemap_fixtures / 'fixtures/ats_job_path_examples.json'
    if 'tests/test_tennant_ordinary.py' in tests:
        inputs['tests/test_tennant_ordinary.py'] = Path(__file__).with_name('sheet_tennant_regression.py')
    if 'tests/test_congatec_ordinary.py' in tests:
        inputs['tests/test_congatec_ordinary.py'] = Path(__file__).with_name('sheet_congatec_regression.py')
    if 'tests/test_krones_ordinary.py' in tests:
        inputs['tests/test_krones_ordinary.py'] = Path(__file__).with_name('sheet_krones_regression.py')
    if 'tests/test_vicor_ordinary.py' in tests:
        inputs['tests/test_vicor_ordinary.py'] = Path(__file__).with_name('sheet_vicor_regression.py')
    for stem in ('ashby', 'carbon_ashby', 'greenhouse', 'lever', 'scout_ashby'):
        path = fixture_root / (stem + '.json')
        inputs[str(path.relative_to(project))] = path
    if 'taleo' in areas:
        areas.add('moxa')
    for area in sorted(areas):
        directory = fixture_root / area
        if directory.is_dir():
            for name in release._tree_metadata(directory, suffix=('.html', '.json', '.xml', '.txt')):
                path = directory / name
                inputs[str(path.relative_to(project))] = path
    protocol = 'docs/wrapper-development-test-protocol.md'
    inputs[protocol] = project / 'dev/wrapper-coder/repo' / protocol
    return inputs


@contextmanager
def sheet_wrapper_source(project, store_base, *, tests, classic=None, modern=None):
    """Yield a private, source-only snapshot for the existing workspace builder."""
    project = Path(project).resolve(strict=True)
    state = project / '.state'
    journal = release.assert_release_settled(state)
    if not journal or journal['state'] != 'COMPLETE':
        raise ValueError('Wrapper work requires an active installed scraper release.')
    binding = journal['release']
    release.assert_active_release_binding(state, binding)
    app = Path('src/job_search_helper')
    app_files = release._tree_metadata(project / app, suffix=('.py', '.json'))
    if release.digest(app_files) != binding['source_manifest_sha256']:
        raise ValueError('Installed wrapper input differs from the active scraper release.')

    fixtures = {}
    for test, fixture_binding, template_name, marker in (
        (CLASSIC_TEST, classic, 'sheet_classic_regression.py', '__CLASSIC_BINDING__'),
        (MODERN_TEST, modern, 'sheet_modern_regression.py', '__MODERN_BINDING__'),
    ):
        if test not in tests:
            continue
        if fixture_binding is None:
            raise ValueError('SuccessFactors wrapper tests require an admitted provider binding.')
        template = Path(__file__).with_name(template_name).read_text()
        if template.count(marker) != 1:
            raise ValueError('Invalid SuccessFactors wrapper regression template.')
        values = tuple(fixture_binding[name] for name in (
            'company_id', 'company', 'configured_url', 'dispatch_ats', 'listing_url'))
        fixtures[test] = template.replace(marker, repr(values))

    inputs = _inputs(project, tests)
    expected = {name: release.metadata(path) for name, path in inputs.items()}
    for relative, metadata in app_files.items():
        name = (app / relative).as_posix()
        inputs[name] = project / name
        expected[name] = metadata
    with TemporaryDirectory(prefix='.sheet-wrapper-source-', dir=store_base) as temp:
        snapshot = Path(temp)
        for name, source in sorted(inputs.items()):
            if source.resolve(strict=True) != source or expected[name]['size'] > 2_000_000:
                raise ValueError('Unsafe wrapper input: ' + name)
            content = source.read_bytes()
            if sha256(content).hexdigest() != expected[name]['sha256']:
                raise ValueError('Wrapper input changed during preparation: ' + name)
            dest = snapshot / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(content)
            dest.chmod(expected[name]['mode'])
        for path, fixture in fixtures.items():
            (snapshot / path).write_text(fixture)
        if (release.source_tree_digest(snapshot) != binding['source_manifest_sha256']
                or any(release.metadata(path) != expected[name] for name, path in inputs.items())):
            raise ValueError('The installed scraper or selected tests changed during preparation.')
        release.assert_active_release_binding(state, binding)
        yield snapshot
