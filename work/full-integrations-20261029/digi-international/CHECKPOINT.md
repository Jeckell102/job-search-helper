# Digi International checkpoint — 2026-11-01

- Company: Digi International (`COMP-0141`)
- Official source: `https://www.digi.com/company/careers`
- ATS/board: UKG / UltiPro at `https://recruiting2.ultipro.com/DIG1008DIGI/JobBoard/bf7d79dc-5bb9-447e-be77-bc5713185792`
- Browser observation: the official link reached the employer-scoped board and displayed 19 opportunities.
- Implementation: Digi is routed through the pinned UKG adapter for tenant `DIG1008DIGI` and board `bf7d79dc-5bb9-447e-be77-bc5713185792`. The adapter validates the external employer board, paginates all result pages, rejects duplicate identities and count/page drift, fetches complete public descriptions, validates board membership, and performs a final inventory/scope reread.
- Focused tests: 25 passed (`PYTHONPATH=src python -m pytest -q tests/test_digi_international.py tests/test_ukg.py`), including Digi scope, pagination, duplicate identity, detail, and final-reread contracts.
- Installation: normal isolated `pip install --no-deps --no-build-isolation --target /tmp/digi-installed-rerun .` was attempted and blocked by the checkout's pre-existing missing `bdist_wheel` packaging support. A source-target isolated import was then verified from `/tmp/digi-installed-rerun` using the current adapter files; the prior `/tmp/digi-installed` target remains available as a prior checkpoint.
- Installed reread 1 (source-target isolated runtime): failed before discovery with `UKG board: Network/timeout failure after bounded retries.`; 0 jobs.
- Installed reread 2 (independent source-target isolated runtime): failed before discovery with `UKG board: Network/timeout failure after bounded retries.`; 0 jobs.
- Terminal outcome: blocked; not counted complete.
- Shared completion ledgers were intentionally not edited.

## Resume instructions

When a runtime can resolve and reach `recruiting2.ultipro.com`, rerun the same focused tests, install into a clean isolated target, and require two independent `fetch_ukg` scans against the exact board URL above. Count Digi only when both scans return `complete`, every public posting has a non-empty full description, the listing and detail identities reconcile, and the final inventory reread is stable. Do not substitute aggregator listings or disable TLS.
