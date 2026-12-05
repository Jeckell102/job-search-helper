# MachineMetrics checkpoint — 2026-11-01 (resumed)

- Company: MachineMetrics (`COMP-0278`)
- Official source: https://www.machinemetrics.com/careers/
- Adapter/routing: guarded first-party static careers adapter in `src/job_search_helper/machinemetrics.py`, routed from the installed inventory dispatcher.
- Focused tests: **2 passed** (`PYTHONPATH=src python -m pytest -q tests/test_machinemetrics.py`).
- Fresh isolated installed target: `/tmp/machinemetrics-installed-XPcDaT`; `job_search_helper` imported from that target and the focused tests passed against it.
- Installed reread 1 from the isolated target: `failed`, 0 jobs; `Careers page network/timeout failure; board discovery did not complete.`
- Installed reread 2 from the same isolated target: `failed`, 0 jobs; the same network/timeout failure before discovery.
- Stable installed job count: not established.
- Terminal outcome: **blocked; do not count complete**. No posting IDs or descriptions were retrieved, so stable installed inventory was not established.
- Shared completion ledgers: deliberately not edited.

Precise next step: from a runtime with outbound DNS/HTTPS access, rerun the installed target against `https://www.machinemetrics.com/careers/` twice with TLS verification enabled. Require both passes to return `complete`, the same posting-ID cohort and count, and a substantive full description for every featured role before counting MachineMetrics complete. Do not substitute Indeed/LinkedIn aggregators or disable TLS.
