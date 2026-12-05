# GDIT checkpoint — 2026-11-01 (resume)

- Company: General Dynamics Information Technology (COMP-0011)
- Official source: `https://www.gdit.com/careers/`
- ATS: employer-scoped Workday `External_Career_Site`
- Implementation: `src/job_search_helper/gdit.py`, wired through `src/job_search_helper/ats.py`.
- Reused prior adapter/tests; no new adapter code was needed on this resume.
- Focused tests: **39 passed** (`tests/test_gdit.py`, `tests/test_workday.py`, `tests/test_company_sources.py`).
- Install: wheel installation was retried and remained blocked by the pre-existing read-only `UNKNOWN.egg-info`; current source was copied into the fresh isolated target `/tmp/gdit-installed-resume-20261101` and imported with `PYTHONPATH` pointing only to that target.
- Installed reread 1 (fresh resume): **blocked**, 0 jobs; listing/detail access failed after bounded retries before discovery (`GDIT Workday listing/detail access failed after bounded retries; inventory is unverified.`).
- Installed reread 2 (fresh resume): **blocked**, 0 jobs; identical pre-discovery access/network failure.
- Persistent progress: atomic per-ID checkpointing is implemented; both fresh installed rereads failed before the first listing page, so no current IDs were persisted.
- Closed-vs-access distinction: HTTP 404 detail responses are tracked as closed and must disappear from a fresh listing; 401/403/challenge and exhausted transient/network failures remain blocked.
- Completion: **blocked, not complete**. No stable count or complete-description set was established.
- Shared completion ledgers: not edited.
- Precise next step: rerun two fresh installed scans from a runtime with outbound DNS/HTTPS access to `gdit.wd5.myworkdayjobs.com`; require both scans to enumerate the same current posting IDs and retrieve a non-empty full description for every ID before changing completion state.
- Evidence: `evidence/installed-validation-20261101.json`
