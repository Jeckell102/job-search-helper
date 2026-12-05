# AMERGINT Technologies checkpoint — 2026-11-01 (resume)

- Company: AMERGINT Technologies (`COMP-0048`)
- Terminal status: **blocked; not counted complete**
- Official source: `https://amergint.com/careers/`
- Current result: the official domain redirects to CACI Space (`https://www.caci.com/space`).
- Successor result: CACI's shared careers board is reachable, but no authoritative AMERGINT-specific employer or business-unit partition was established.
- Installed normal pipeline rereads: 2/2 blocked before board discovery; the fresh resume attempts failed because this runtime could not resolve `amergint.com`.
- Fresh isolated target: `/tmp/amergint-installed-moMz32`; source-target import succeeded. A normal wheel install was attempted but remains blocked by the pre-existing read-only `UNKNOWN.egg-info` artifact.
- Stable installed job count: not established.
- Focused regression: `tests/test_amergint.py` covers routing, cross-company guard, redirect-page partial handling, and access-denial handling.
- Shared completion ledgers: intentionally untouched.

## Resume attempts

- Focused command: `PYTHONPATH=src python3 -m pytest -p no:cacheprovider tests/test_amergint.py -q` → **3 passed**.
- Official-source recheck: `curl -sSIL --max-time 30 https://amergint.com/careers/` → DNS failure (`Could not resolve host: amergint.com`) in the current runtime. Existing evidence still records the last reachable official result: redirect to CACI Space, with no AMERGINT-specific inventory.
- Installed reread 1: `PYTHONPATH=/tmp/amergint-installed-moMz32 python3` calling `fetch_inventory(...)` → `failed`, 0 jobs, 0 descriptions; reason: `Careers page network/timeout failure; board discovery did not complete.`
- Installed reread 2: same isolated target and command in a fresh process → identical `failed`, 0 jobs, 0 descriptions result.
- The two runs did not establish a stable count or complete full-description inventory. AMERGINT remains **incomplete and uncounted**.

Do not count AMERGINT as complete or as zero jobs unless a first-party scoped feed or explicit CACI/ARKA employer partition becomes available and passes the full installed two-reread gate.
