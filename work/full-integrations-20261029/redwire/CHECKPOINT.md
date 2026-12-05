# Redwire checkpoint — 2026-11-01 (resume)

- Company: Redwire (`COMP-0378`)
- Official source sets: `https://careers.rdw.com/jobs/search` (Space/Clinch) and `https://jobs.jobvite.com/edgeautonomy-careers/jobs` (Defense Tech/Jobvite)
- Adapter: `src/job_search_helper/redwire.py`
- Implementation: composite two-board inventory, reusable anonymous session, per-host pacing, board-prefixed IDs, URL/title-location deduplication, listing reconciliation, full descriptions, and durable `progress_factory` checkpoints for Space.
- Focused tests: **4 passed** (`tests/test_redwire.py`): multi-board pagination/reconciliation, installed dispatch, inventory drift, and unresolved-board partial handling.
- Resume verification: Redwire's official site links `Join Our Team` to `https://careers.rdw.com`; the current Redwire newsroom describes Edge Autonomy's integration into Redwire Defense Tech; `https://jobs.jobvite.com/edgeautonomy-careers/jobs` is titled `Redwire Defense Tech Careers` and exposes official open-position links. No aggregator was used.
- Install status: isolated source-target install succeeded at `/tmp/redwire-resume-installed-20261101-src`; installed import and dispatcher symbols verified. A wheel install was also attempted at `/tmp/redwire-resume-installed-20261101` but was blocked by the repository's pre-existing read-only `UNKNOWN.egg-info` artifact.
- Installed reread 3: **blocked/partial**, 0 jobs; the installed normal pipeline failed before public discovery with `Careers page network/timeout failure; board discovery did not complete.` for Space, and the Defense Tech board could not be established through the same bounded transport path.
- Installed reread 4: **blocked/partial**, 0 jobs; identical failure reason and no board inventory.
- Stable two-board installed inventory: **not established**.
- Completion: **BLOCKED; not counted complete**.
- Evidence: `work/full-integrations-20261029/redwire/evidence/installed-validation-20261101.json`
- Resume report: `work/full-integrations-20261029/redwire/REPORT.md`
- Shared completion ledgers were not edited.
