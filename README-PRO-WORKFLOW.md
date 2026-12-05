# Current scraper and review workflow

Run `./job-search-scraper start` for a fresh scan or `start --resume` for the latest interrupted scan. The scraper persists inventories and plans locally with the installed SQLite backend and publishes through its run-scoped, guarded Sheets synchronizer. Keep all of `.state` for recovery.

`./job-search-reviewer` is the managed three-pass reviewer, not an alias for the scraper. Follow [the canonical local review guide](prompts/CONCURRENT-REVIEW-RUNS.txt) and the existing Google Drive AI Prompt. Each worker uses its own run ID; reviewers share durable claims and serialize publication using the Sheets writer lock. The helper makes no model API calls.

See [README](README.md) for configuration and [the automated workflow](README-AUTOMATED.md) for startup, publishing, shutdown and recovery. Earlier v3.2/v3.3 changelogs and installers are historical migration artifacts, not the current operating instructions.
