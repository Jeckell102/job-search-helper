# Discovery and current handoff

**AWAITING_ACCEPTANCE • December 5, 2026, 6:28 AM EST.** Project `partial-wrapper-intake-a0eaf35b-4f21-4d23-b231-0545b1b371ba`, coordinator `e3c3a152-8bd6-4d51-b316-7c41a1aa2480`. Source delivery and isolated acceptance tests are complete. Register (private local record) and start announcement (private local record) were verified at startup. This folder is the canonical project record. The user accepted closure of the development project dashboard after authorizing a dashboard-only rollout. Scraper intake activation remains outside the rollout.

## What the three discovery lanes found

The full scan ended with 287 partials. The scraper recorded 12 adapter failures, one pagination failure and one full-description failure that met engineering intake rules. It created 14 requests. Among the remaining 273 results, 271 have frozen company source facts and two lack them. Source facts alone establish neither an actionable defect nor permission to dispatch. The separate TGW scan adds one occurrence for a company already in the full scan.

| Path | Findings from saved runs | Design consequence |
|---|---|---|
| Direct evidence | Ten additional untyped results described provider listing, membership or pagination issues. Five described missing titles or descriptions. The 15 are candidates for better evidence capture. The Oracle parser combines missing titles and missing external text into one message. The browser fallback only forwards certain direct failures when its result wins. | Record the exact check that failed, expected versus observed fields, listing range or distinct identity counts, source and whether the direct or browser result supplied the evidence. Preserve only evidence that still applies after fallback. [Oracle detail check](../../../src/job_search_helper/oracle.py) and [browser fallback](../../../src/job_search_helper/browser_scraper.py). |
| Investigations and holds | Forty-four untyped partials had pending detail links. Eighteen also had saved jobs. Of 4,402 pending links across these companies, 4,249 had no recorded attempt, 149 had an attempt, and four had no matching progress row. TGW retained the same 885 links across five locale paths in both scans. Each time it tried five links twice, saved zero descriptions and left 880 untouched. Four attempted links were in the general career-at-TGW section. | Record the originating link context, matched public page identity, response status and fields available to extract. A candidate URL, a translated page and a distinct verified vacancy are different things. Keep a missing-evidence hold when source identity cannot be verified. [Saved partial projector](../../../src/job_search_helper/company_repair_checkpoint.py) and [per-link progress](../../../src/job_search_helper/browser_progress.py). |
| Shared provider requests | Oceaneering, Honeywell Aerospace, Vertiv and Garrett Motion reported the same Oracle detail rejection across two finished full scans. Their latest scan retained 3,512 postings. NXP Semiconductors and Ribbon Communications both returned Workday HTTP 422 on the first listing page across three finished full scans, with zero saved for both. Four Oracle leads overlap the 15 above. | Compare one small failing and, where available, passing example of the provider operation. Preserve tenant, scope, locale, request shape, expected behavior and each employer's identity. Group only when the examples establish one defect. These are two potential groups with no proven common fix. [Workday listing request](../../../src/job_search_helper/workday.py). |

Earlier full-scan comparisons used `CYC-EF955F64B304` and `CYC-FB3E55FB0C35`. These leads came from read-only discovery. No employer was fetched to create a fixture.

## Existing integration constraints

The ordinary wrapper path consumes a producer-stamped, source-bound request. The existing escalation bridge cannot turn an untyped diagnosis into such a request on its own. The old terminal observer reported a changed runtime, excludes single-company scans, and its whole-cycle check found 39 matching outcome rows where the full run had 851 companies. Restarting it would not cover the two acceptance examples. Reuse the per-company saved checkpoint and current identity checks. Design a distinct, evidence-bound promotion path without backdating a scraper observation or changing observer enrollment. [Request producer](../../../src/job_search_helper/wrapper_handoff.py), [escalation bridge](../../../src/job_search_helper/company_repair_escalation.py), [observer checks](../../../src/job_search_helper/company_repair_ordinary_observer.py).

## First product check

From the repository root, run:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python docs/project/partial-wrapper-intake/evidence/kickoff_replay.py
```

The kickoff run exited 0. It opened native databases read-only, verified saved checkpoints and existing indexed request identities, and wrote only to an automatically removed private temporary ledger.

| Saved run | Verified partials | Existing requests | Unindexed with frozen source facts | Unindexed missing source facts |
|---|---:|---:|---:|---:|
| Full `CYC-F113C4713990` | 287 | 14 | 271 | 2 |
| TGW `CYC-F6BE9CB64FA0` | 1 | 0 | 1 | 0 |

The existing repair ledger recorded one TGW case and two dated occurrences after both inputs were presented twice. This establishes that the ledger can support the required repeat behavior. At the initial checkpoint, the later source-level routing, promotion, shared request and card checks had not yet run. See the final checkpoint below.

## Scope review and next action

The initial chat prompt allowed a single-company live scan and said to verify a provider fix at each employer. The independent reviewer agreed those provisions could turn request creation into wrapper development. The binding replacement is [GOAL.md](GOAL.md). It addresses model dispatch, reproducing defects through live visits, provider repair, production replay, throughput tuning, historical cleanup, evidence collection growth, dashboard expansion and open-ended QA. A synthetic or saved proof can validate the intake decision. Never report it as a successful employer repair.

The initial forecast was **7:30 AM EST** for a direct request in a disposable store. First trace an existing failure through the normal request reader. Then add only the missing evidence capture or request-linking behavior that check demonstrates. The initial delivery forecast was **5:00 PM EST**, conditional on continued development and usable fixtures. No immediate external blocker. Three discovery lanes have finished, and the independent reviewer has delivered the kickoff and scope reviews. No worker or background implementation was started by this project.

## Implementation checkpoint • 6:17 AM EST

The same coordinator resumed the active goal and verified the existing private register row, owner, board announcement and absence of an accepted History entry. The three implementation lanes are employer-specific evidence capture, case recording and promotion, and the Wrapper card. The scope reviewer remains independent. All use inherited agent settings. The project-wide forecast remains 5:00 PM EST assuming uninterrupted development.

The serving dashboard imports the checkout on every collection tick. All product edits and offline tests therefore use the project-owned isolated source tree at `work/partial-wrapper-intake-a0eaf35b/candidate/`. It contains application and test source, with no credentials, operational databases, workers or deployment. `work/partial-wrapper-intake-a0eaf35b/source-baseline.json` pins original file digests. The copyable goal prohibits writes to Sheets during implementation, so this local checkpoint carries ongoing status. Startup reporting was completed before that restriction. No new conditional permission is needed for independent work in the candidate.

## Final checkpoint

The 19-path candidate is retained under `work/partial-wrapper-intake-a0eaf35b/candidate/`. The [exact patch](evidence/partial-wrapper-intake.patch) and [source manifest](evidence/candidate-manifest.json) preserve the deliverable independently of the working copy. All candidate and checkout preimage hashes matched the manifest and the patch passed `git apply --check` on resumption. The patch has not been applied to the serving checkout.

### Acceptance audit

| Requirement | Observed result |
|---|---|
| Direct request with source-bound proof | Eight focused offline tests passed for bounded evidence capture, normal provider dispatch with injected fixture transports, checkpoint integrity and durable capture. The new evidence uses a separate field and preserves existing native failure and publication formats. The integrated fixture resolved a new direct request through the normal request reader. Initial capture supports the existing Komatsu, SES and Belden listing branches. Other unclassified defects remain eligible for investigation when suitable evidence is absent. |
| Route every saved partial | The integrated terminal-cycle replay accounted for all 287 full-scan cases. It retained 14 exact existing engineering request payloads, 165 investigations and 108 holds. |
| Promote the original investigation | A later native example supplied distinct evidence with its source and checkpoint lineage. The fixture promoted the original case and the normal request reader returned the resulting linked request. |
| Shared request with separate evidence | Two synthetic employer examples reached the same existing shared parser check and linked to one request, with each employer's distinct evidence retained. A lookalike stayed an investigation. A manual hold stayed held. |
| Deduplication and recovery | Both saved cycles and both fixture cycles were replayed. TGW appeared once as a case and twice as observations. No new duplicate cases, requests or occurrences appeared on repeat. A durable pending-intake marker recovered on a later normal local sync. Pending projection was shown as unavailable. |
| Wrapper card and exact identities | The normal read-only request reader was exercised for the synthetic shared request. The real dashboard projection, normalization and renderer displayed all 288 saved occurrences under their scan and case reason. Individual company IDs and group dispositions appear in collapsed scan details. The local reader retains exact evidence and request references, with no raw records exposed by the dashboard. |

The saved and synthetic replays completed successfully with exit 0 after the final integrated correction.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout 35 .venv/bin/python -B docs/project/partial-wrapper-intake/evidence/acceptance_replay.py
```

Final output (sanitized, 0.914 seconds):

```text
Saved observations: {"cases": 287, "current_requests": 14, "holds": 108, "investigations": 165, "occurrences": 288, "questions": {"inspect_coverage": 32, "inspect_details": 40, "inspect_listing": 93}, "reasons": {"access": 62, "missing_source": 2, "transport": 44}, "request_cases": 14, "requests": 14, "shared_requests": 0, "with_evidence": 288}
Synthetic examples: {"cases": 4, "current_requests": 1, "holds": 1, "investigations": 1, "occurrences": 5, "questions": {"inspect_coverage": 1}, "reasons": {"manual_hold": 1}, "request_cases": 2, "requests": 1, "shared_requests": 1, "with_evidence": 5}
```

The checkpoint reference count measures evidence of a saved observation, including the two cases missing verified source information. It does not indicate 288 confirmed engineering defects. Current request counts in this isolated replay describe linked case records before operational wrapper admission. The 14 legacy identities were preserved in the read-only index projection, and existing scheduler and task records were untouched.

Additional focused checks: intake 3 passed in 0.19 seconds, dashboard 2 passed including individual occurrence rendering, direct capture 8 passed in 0.74 seconds. [Direct-capture commands, hashes and exception](evidence/direct-capture-check.md). The first evidence fixture missed a discovery transport override and was stopped with exit 143. A public SES GET may have been attempted, but the available output cannot establish a connection or response. The corrected attempt blocked sockets from process startup and recorded zero socket events. The final integrated replay blocked socket and subprocess activity. All fixtures used disposable stores, captured checkpoints or synthetic examples. No wrapper was created, installed or validated, and no operational queue was changed.

The independent scope reviewer accepted the integrated source-level result and advised stopping additional QA. All project lanes have completed. No remaining acceptance test requires another scan or a live wrapper. Review artifacts: [saved-run card](evidence/saved-wrapper-card.html), [synthetic card](evidence/fixture-wrapper-card.html), [acceptance replay](evidence/acceptance_replay.py).

Both ETA fields are COMPLETE for the authorized development scope. The private development register last verified the startup owner and remains at its earlier checkpoint because the active goal prohibited Sheets writes and this project preserved that restriction. No archive, commit, push or cleanup has occurred pending explicit user acceptance. Separate authorization is needed for production integration and any resulting live behavior. The new request reader supports explicit linked-request IDs. Dispatch and native operational admission were outside this project's scope.

## Copyable resume prompt

```text
Resume the Partial scans and wrapper repair requests project in /home/chris/job-search-helper_old. Read AGENTS.md and docs/project/partial-wrapper-intake/{README,GOAL,ROADMAP,HANDOFF}.md. Use project ID partial-wrapper-intake-a0eaf35b-4f21-4d23-b231-0545b1b371ba. The isolated source and acceptance replay are complete, pending user acceptance. Verify the prior coordinator has stopped before taking ownership. Preserve the verified patch and evidence. Do not build a wrapper, run a scan or deploy without separate authorization.
```

## Dashboard-only delivery • December 5, 6:35 AM EST

The user authorized updating the existing operational Wrapper card. The dashboard source was prepared separately in `work/partial-wrapper-intake-a0eaf35b/dashboard-only/`, with exact preimages under `before/`. The serving checkout's unrelated launcher changes were preserved, and only the repair probe's response bound was expanded. The dashboard contract, render, probe and launcher were installed together with the sanitized saved-run preview. The preview is separately labeled historical and disappears when an installed intake ledger provides data. The existing live queues continue to use the existing sources. This does not install the scraper intake implementation or enable engineering or investigation dispatch. The original source patch and manifest remain the acceptance evidence for that implementation. Future rollout must reconcile the already installed dashboard files rather than reapply the old full patch blindly.

At 6:36 AM EST, the served page was verified with the saved-preview label, both existing live queues, and two appearances of TGW. The direct probe and focused dashboard checks passed. The live intake tables are still absent. Closure requested by the user: "ok close out the project dashboard as well".
