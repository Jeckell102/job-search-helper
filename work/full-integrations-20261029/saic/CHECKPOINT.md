# SAIC integration checkpoint — 2026-11-01

- Company: SAIC (`COMP-0002`)
- Official routes: `https://jobs.saic.com/?bid=5081` and `https://jobs.saic.com/search/jobs`
- ATS: SAIC TalentBrew
- Implementation: exact company-scoped routing; reused Playwright session/context; HTTP and HTTP-200 challenge detection; bounded pacing/cooldown; pinned pagination; duplicate/identity/description validation; final inventory reconciliation; durable resumable detail records through `BrowserProgress`.
- Official-source recheck: both `https://jobs.saic.com/?bid=5081` and `https://jobs.saic.com/search/jobs` were opened successfully as SAIC TalentBrew pages; no parent or aggregator board was accepted.
- Focused tests: **10 passed** against the fresh isolated installed source target.
- Fresh isolated target: `/tmp/saic-installed-current-JQAq16/job_search_helper`.
- Install: isolated source-target package validated. A normal wheel install remains blocked by the unrelated read-only `build/` artifact.
- Installed rereads: **2 attempted with elevated execution; both reached the official board and were rejected HTTP 403 before listing discovery**. Non-elevated attempts failed earlier at Chromium launch with `TargetClosedError`.
- Terminal outcome: **blocked, not counted complete**. No inventory count was inferred from the 403 responses; TLS remained enabled and no human verification was bypassed.
- Evidence: `work/full-integrations-20261029/saic/evidence/installed-validation-20261101.json`
- Shared completion ledgers: intentionally not edited.
- Retry condition: rerun in a runtime whose browser session is accepted by the official TalentBrew/Cloudflare edge (or use an employer-authorized browser session), then require two successful installed rereads with complete, stable inventory and full descriptions before reporting complete.
