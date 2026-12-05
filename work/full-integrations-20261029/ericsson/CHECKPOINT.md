# Ericsson checkpoint — 2026-11-01

Ericsson's official careers portal is `https://jobs.ericsson.com/careers`.
The captured browser contract shows an employer-scoped Eightfold PCSx search
with 422 jobs, 10 jobs per page, 43 pages, and full descriptions rendered for
the selected `/careers/job/<position_id>` detail route. The dedicated adapter
now exhaustively validates all `start` pages, validates every detail, and
atomically checkpoints listing pages and completed details for restart.

The installed normal-pipeline validation reached the official careers source
both fresh installed normal rereads failed after bounded retries with
`Network/timeout failure`; stable inventory and complete published descriptions
could not be established. This is a confirmed external blocker, not a verified
zero-opening result. No shared completion ledger was edited.
