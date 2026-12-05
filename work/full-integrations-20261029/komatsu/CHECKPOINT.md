# Komatsu checkpoint — 2026-11-01

- Company: Komatsu (`COMP-0240`)
- Official source: https://www.komatsu.com/en-us/careers → https://komatsu.jobs/viewalljobs/
- Implementation: HTML-first canonical identity/detail fallback; API/HTML membership reconciliation; ID-less API rows require canonical URL mapping; explicit independent-dealer taxonomy is excluded only when published by the API.
- Focused tests: **4 passed** — ID-less payload reconciliation, API-only divergence, HTML-only divergence, and evidence-based dealer exclusion.
- Focused test command: `PYTHONPATH=src python3 -m pytest -q tests/test_komatsu.py` — **4 passed** (the system `pytest` entry point was unavailable; Python module invocation was used).
- Install: isolated source-target import at `/tmp/komatsu-resume-installed-20261101` succeeded. Normal wheel build remains blocked by the pre-existing read-only `UNKNOWN.egg-info`/build artifact.
- Installed reread 1 (2026-11-01T17:00:01-05:00): **failed**, 0 jobs — `Network/timeout failure after bounded retries` before HTML discovery.
- Installed reread 2 (2026-11-01T17:00:01-05:00): **failed**, 0 jobs — same network/timeout blocker before HTML discovery.
- Terminal status: **blocked, not complete**. Stable installed inventory and full-body coverage were not established.
- Evidence: `work/full-integrations-20261029/komatsu/evidence/installed-validation-20261101.json`

Shared completion ledgers were intentionally left unchanged.

## Resume checkpoint

The prior ID-less API blocker was addressed by reusing the HTML-first canonical identity path and reconciling API membership against the official HTML board. The current validation environment still cannot reach the official `komatsu.jobs` host, so no live inventory, stable count, or full-description set was established. Precise next step: from a runtime with outbound DNS/HTTPS access, import from `/tmp/komatsu-resume-installed-20261101` (or recreate that isolated target from the current source) and run two separate successful scans of `https://komatsu.jobs/viewalljobs/`; require identical canonical posting IDs, exact API/HTML membership, and a non-empty canonical full description for every posting before counting complete.
