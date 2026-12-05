# Direct evidence from a rejected listing page

The isolated candidate captures a small listing example when the number of distinct postings exactly matches the range shown on the page and the parser rejects that complete range because it expects a fixed number of rows. Komatsu's 50-row parser and the shared 25-row parser used by SES and Belden have separate defect identities. The sample keeps the public board, pagination counts and source-specific numeric aliases for the postings. It contains no employer page body or job description.

The native inventory database stores the sample alongside the fetched result and commits them together. The ordinary checkpoint includes the sample in its fingerprint when present. Older checkpoint fingerprints still verify. Frozen inventory and publication plans exclude the sample. The original typed failure and wrapper queue are unchanged by the provider capture.

## Source check

Isolated checkout for every command below was `/home/chris/job-search-helper_old/work/partial-wrapper-intake-a0eaf35b/candidate`. Scope was three local structural examples through ordinary provider dispatch, one insufficient-evidence lookalike, native checkpoint and employer bindings, SQLite migration/retry, and preservation of the existing Komatsu and durable-failure behavior. All employer data in these tests was synthetic.

**Attempt 1, stopped.** Exit 143 after a termination signal, within the 30-second time limit. No test count or network receipt was returned. The fixture gave the parser an injected general transport but missed its separate discovery transport. If execution reached the SES route, production parser code could have resolved the public hostname and attempted a public GET. Available local output does not show whether a connection completed or data was returned. No site was contacted to investigate this uncertainty.

```sh
env PYTHONPATH=src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 timeout 30s /home/chris/job-search-helper_old/.venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_partial_wrapper_evidence.py tests/test_komatsu.py tests/test_local_pipeline_outcome_recovery.py
```

**Attempt 2, source accepted.** After injecting both transports, 8 tests passed in 0.74 seconds. Exit 0. The audit hook loaded before site packages and pytest, and it saw zero socket events. This tests the isolated implementation. No production registry, worker, model, installation or queue participated.

```sh
env PYTHONPATH=src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 timeout 30s /home/chris/job-search-helper_old/.venv/bin/python -B -S - <<'PY'
import sys
blocked = []
def offline(event, args):
    if event.startswith('socket.'):
        blocked.append(event)
        raise RuntimeError('Offline case-evidence fixture forbids network access')
sys.addaudithook(offline)
import site
site.main()
import pytest
result = pytest.main(['-p', 'no:cacheprovider', '-q', 'tests/test_partial_wrapper_evidence.py', 'tests/test_komatsu.py', 'tests/test_local_pipeline_outcome_recovery.py'])
print('blocked socket events:', blocked)
sys.exit(2 if blocked else result)
PY
```

The first test file's SHA-256 was `c936d71c69469bcf8b384377dfdd9369e953ce94b6d5660ceb37e97e05f3da1e` on attempt 1 and `005aacba6bfc63f8836492b63ad01055acb95cdfcb4fbfa2939cba86c34e8fb6` on attempt 2. The other two fixture files were unchanged.

```text
444872d8de92f92cdbb6a877305340ede52777f3537cd490899704b3b1509768  src/job_search_helper/ats.py
95a2243abe13411f3ccfadaf3d66f2aca7a6f6ac25a25a58a61b23937e622710  src/job_search_helper/komatsu.py
fa4ec61f0efbdc114413ae98146a1db6c75e667ee4ff42beef93fc593bea9b7b  src/job_search_helper/successfactors.py
bb900f8d8dc8bb64196346c6767445f805e3ac40197e4777d529306a992527b6  src/job_search_helper/partial_wrapper_evidence.py
843c4c47706700a4f6124070a6030a8f056642645bd80c1d91216b3097dc65b9  src/job_search_helper/inbox.py
654dc708d20e059c75ab6e49dc009e29e9ed5fb4f6e9ed604a5b087ea2e67f96  src/job_search_helper/local_pipeline.py
2f0ff59dac4a1e088908bc0e2abf3c0d9efd046ae38e755b5d3a4973f4b9e4a2  src/job_search_helper/company_repair_checkpoint.py
277f9dba64a6f7e5e0ddf361da4fd78409b3988d174c8d6c98cc05680b6d298b  tests/test_komatsu.py
e061d2fbd6cb39382f30aa3b67c9df7cb11037c26439c0fa71af38ea4f274359  tests/test_local_pipeline_outcome_recovery.py
```
