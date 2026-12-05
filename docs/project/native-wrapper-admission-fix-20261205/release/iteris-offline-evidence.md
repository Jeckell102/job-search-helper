# Isolated Iteris correction — ACCEPT_SOURCE_ONLY
December 5, 2026; parent project native-wrapper-admission-fix.
Scope: COMP-0843, Iteris, source https://www.iteris.com/careers, exact configured ATS label "Official careers page". No serving source/DB or control mutation; no network access, native invocation, inference or live scan.

Retained read-only native public source evidence: WRAP-9ab8406c30 receipt 7752 returned the employer careers page with navigation "Open Positions" linking https://us241.dayforcehcm.com/CandidatePortal/en-US/iteris and two body links ("View Our Open Roles Here", "View Positions") to https://usr58.dayforcehcm.com/CandidatePortal/en-US/iteris. These bind the same named Iteris tenant; the candidate confirms current matching links, uses the body link preferentially, selects exactly one portal, and holds on missing, foreign or unrecognized Dayforce portal. Access denial is held; no alternate route. The existing bounded browser collector is invoked directly by the specific Iteris wrapper, not as fallback from the generic dispatcher. It cannot prove whole-tenant membership; retain only in-scope results and mark partial, never closure. The browser collector is host-scoped rather than tenant-path-scoped internally; final returned URL and all jobs and pending URLs are checked against the exact selected tenant path, and the wrapper refuses out-of-scope data. This does not prove actual live listing availability or provider completeness.

Source binding:
- current ats.py preimage SHA-256 3b63e5f94f3a5e1f88b7cd6c00d7fcfb2d1c03b04434aac7fc0659d8af00f777
- candidate ats.py SHA-256 d04c1426c1f99ad655516f0915095a31d0b008ba722c191a9836904320b05963
- new company_comp_0843.py SHA-256 8af87f552d768cb74d30cb6e7e2b9e2f1b1bff721603be1466b5e72b72a0de67
- test fixture SHA-256 b1d280f501561ae1249ef4b69068b9f7d1023e8ff07b27aaaaed317f6c97236e
- patch: iteris-wrapper.patch (only the three exact named files)
- focused-test.log SHA-256 33ceaa0d737d4006ec8ba3fe8bdb5c94696ba33d8c2c6ca14092b20570b1c688

Question: Does the real dispatcher import the concrete wrapper, recognize the exact configured label, confirm current official links, route once to the bound tenant, preserve scoped positives as partial, and hold on missing/ambiguous/denied/foreign data? The fixture injects synthetic markup based on the retained official anchor identities and mocks the existing browser collector; socket and DNS calls are hard-failed. It does not claim an actual sampled job or verified browser detail schema.
Command (cwd <repository>/docs/project/native-wrapper-admission-fix-20261205/work/iteris-correction):
```
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" timeout 30s <repository>/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_iteris_wrapper.py
```
7 passed in 0.07s on final revision (one known initial fixture run before replacing project-path assertion also passed, 7 in 0.08s). No failed/skipped cases. One targeted dispatcher regression, browser mocked, actual company source binding and negative paths covered. Import path asserts dispatcher/provider share workspace package. Native owner must capture genuine immutable test evidence for the exact corrected candidate; offline passing fixture alone does not confer live admission. Next proving test: native one-company validation after exact source receipt binding with actual wrapper invocation and terminal readback; do not infer complete collection from a bounded partial scan.
