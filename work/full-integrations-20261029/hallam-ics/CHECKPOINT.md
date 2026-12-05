# Hallam-ICS resume checkpoint — 2026-11-01

- Company: Hallam-ICS (`COMP-0397`)
- Official careers page: <https://www.hallam-ics.com/careers>
- Official ATS source: the company-specific SaaShr/UKG Ready portal at `https://secure7.saashr.com/ta/6211585.careers?CareersSearch=&career_portal_id=4915719&ein_id=118982210&lang=en-US`.
- Implementation: installed routing to a guarded anonymous SaaShr adapter. It uses a cookie-backed in-memory session, bounded pacing/retries, same-tenant scope checks, bounded pagination, termination reconciliation, complete-description validation, and BrowserProgress persistence for missing-detail resume.
- Reused adapter: `src/job_search_helper/saashr.py`, routed by `src/job_search_helper/ats.py` for this company ID/name; no new adapter code was required in this resume.
- Reused focused tests: **3 passed** (`tests/test_hallam_ics.py`) against the newly isolated installed package at `/tmp/hallam-ics-installed-20261101`.
- Isolated install: **succeeded** by building from a writable temporary source copy because the checkout `build/` directory is read-only.
- Installed normal reread 1: **failed before discovery** after bounded retries; source repair resolved to the pinned tenant, then `SaaShr network/timeout failure after bounded retries.`
- Installed normal reread 2: **failed before discovery** with the same bounded network failure.
- Full inventory/descriptions: **not established**.
- Completion status: **BLOCKED; not complete and not counted**.
- Shared completion ledgers: **not edited**.
- Evidence: `work/full-integrations-20261029/hallam-ics/evidence/installed-validation-20261101.json`
- Precise next step: rerun both installed scans from a network-enabled runtime; require complete full-description inventories and identical counts/IDs across the adapter reread before completion.
