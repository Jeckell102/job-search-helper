# Vertex Solutions checkpoint

- Company: Vertex Solutions (`COMP-0338`)
- Official source: `https://www.vertexsolutions.com/careers/`
- ATS/source: Indeed employer dashboard linked by the official careers page
- Adapter reused: `src/job_search_helper/vertex_solutions.py`
- Focused tests: **3 passed**, including against the isolated target
- Isolated installed target: `/tmp/vertex-solutions-installed-20261101-resume`; import verified from that target
- Installed reread 1: **failed**, 0 jobs, before discovery: `Careers page network/timeout failure; board discovery did not complete.`
- Installed reread 2: **failed**, 0 jobs, before discovery with the same reason
- Stable installed inventory: not established
- Terminal status: blocked; not counted complete
- Evidence: `evidence/installed-validation-20261101.json`
- Report: `REPORT.md`
- Shared completion ledgers: untouched

Precise next step: from a runtime with outbound DNS/HTTPS access to `www.vertexsolutions.com`, rerun the isolated installed target twice. Confirm the official careers page still links to an employer-scoped public inventory; do not use the Indeed employer-management dashboard or any aggregator as an inventory source. Count Vertex only if both runs return a complete, stable company-scoped inventory with a non-empty full description for every posting.
