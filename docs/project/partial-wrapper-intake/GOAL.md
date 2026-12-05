# Goal to copy into a new session

Improve how partial scraper results create wrapper repair requests. Finish when the correct request, investigation, or hold is recorded once, linked to its evidence, and visible on the Wrapper card. The deliverable is request creation. Building a wrapper is outside this project.

## Deliver three behaviors

1. Create a direct engineering request when existing source-bound evidence identifies a specific defect. Where evidence is lost, capture the smallest sanitized example during an already authorized fetch. Preserve the distinction between an attempted failure and a link that was never visited.
2. Give every other partial a visible investigation or a hold with a plain-English reason. An investigation here is a record. It can accept supplied evidence and become a request on the same case. A repeat observation of an unchanged issue adds its scan occurrence once. Respect current source, ownership and manual holds.
3. Let one engineering request link multiple employers when employer-specific evidence demonstrates the same provider issue. Keep each employer, source revision and occurrence traceable. A shared provider name, HTTP status or error message alone is insufficient.

## Acceptance and required QA

- Use saved full scan `CYC-F113C4713990` and single-company scan `CYC-F6BE9CB64FA0`. Account for 287 full-scan partials and preserve the links to the 14 existing requests. TGW's two observations must resolve to one case. Replaying both inputs again must introduce zero new cases, requests or occurrences.
- Use a disposable store, saved evidence and small sanitized fixtures. Exercise one direct request, one investigation promoted after additional evidence, one explicit hold, and one shared request linked to two employer examples. Include one lookalike with insufficient evidence that stays separate. Reuse these cases to check repeat processing and preservation of holds.
- Read the resulting records through the normal request reader and render the Wrapper card from that isolated state. Verify request identity, evidence links, separate counts and hold reasons. Keep synthetic examples identified as such. Distinguish saved-run, offline and installed observations.
- Test planning rule: identify the acceptance bullet the test answers and the decision its result will change. Run the test only when both are clear. Use one focused attempt and one material correction per gap. After two attempts without progress, record the gap and proceed with the other criteria. An unverified criterion stays open. Stop once the criteria pass. Report any exceptions plainly.

## Hard boundaries

- No wrapper creation, code generation for a wrapper, edits to fix a provider or parser, live validation of a wrapper, installation, deployment or release. No model calls or worker dispatch. Reading 14 existing requests means preserving their identities, never sending them again.
- No full or single-company scans, live site visits, bulk retries, real queue inserts, or changes to production ledgers, Sheets, inventory, job history or publication. Use fixture stores with workers disconnected. Keep working services running. A production rollout or live delivery test needs its own authorization.
- Evidence capture may observe data the fetch already has. Do not add network requests, alter scraping behavior, collect full pages or sessions, or build an evidence archive. Keep only the sanitized structural example needed for the decision. Respect access restrictions and existing manual holds.
- No scheduler, admission, observer enrollment, queue throughput, model, Jetson, learning-library or infrastructure repairs. Limit dashboard changes to the existing Wrapper card. If an adjacent system blocks a check, record the dependency and the smallest separate decision required.
- Reuse existing case, request and source identities wherever they fit. Keep historical occurrences distinct from currently eligible work. Preserve previously blocked, claimed, superseded and awaiting-validation items. Never reopen a settled request merely because the same evidence appeared again.
- A diagnostic record needs a next question or a specific hold reason. Opening a record does not authorize a research agent, a site crawl, a search for the employer's new careers page, or a fix for its access problem. For provider groups, check the connection between supplied examples without patching or requalifying the adapter.
- No target number of new engineering requests, historical backlog cleanup, repairing individual companies, proving improved job counts, or validating an employer's full inventory. Preserve separate cases for different failures at the same company. Show uncertainty as an investigation or hold.
- Do not create additional goals, milestones, redesigns or QA campaigns. Obtain the user's approval before expanding the project boundary. Continue independent in-scope work while an exception is open.
