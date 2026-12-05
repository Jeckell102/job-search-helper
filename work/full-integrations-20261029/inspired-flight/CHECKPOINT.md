# Inspired Flight Technologies checkpoint — 2026-11-01 (resume)

- Company: Inspired Flight Technologies (`COMP-0172`)
- Official careers page: <https://www.inspiredflight.com/careers>
- Official ATS source: no separate public ATS was exposed; the installed route remains the employer-scoped Browser fallback for the official careers page.
- Routing: `src/job_search_helper/company_sources.py` preserves the exact employer identity and official careers URL.
- Focused tests: 4 passed (`tests/test_inspired_flight.py` and `tests/test_batch_59_b.py`) on resume.
- Isolated target install/import: source-target install succeeded at `/tmp/inspired-flight-installed-20261101`; importing `job_search_helper` resolved from that target.
- Native wheel install: attempted, but the repository's pre-existing read-only `UNKNOWN.egg-info` artifact prevented wheel creation; source-target isolation was used for the installed rereads.
- Installed normal pipeline reread 1: failed before board discovery with `Careers page network/timeout failure; board discovery did not complete.`
- Installed normal pipeline reread 2: same failure.
- Controlled browser recheck: the official careers page loaded over HTTPS. It exposes no public ATS, posting links, or job inventory; it says candidates who do not see a matching role may email `jobs@inspiredflight.com`.
- Generic installed browser fallback: timed out without producing a verifiable inventory.
- Terminal blocker: the official page is reachable in a browser but exposes no employer-scoped public inventory, while the installed runtime cannot complete source discovery. A zero-job conclusion is not certified because the page does not state that there are no openings and the email-only path is not a scrapeable inventory.
- Precise next step: rerun from a network-enabled installed browser runtime; inspect any newly linked first-party ATS or structured job feed. If the careers page remains email-only, keep this company uncounted and record the page as having no verifiable public inventory.
- **Do not count complete.** Shared completion ledgers were not modified.
