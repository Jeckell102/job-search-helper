# Scythe Robotics checkpoint — 2026-11-01

Scythe Robotics (COMP-0506) is not counted complete.

- Official source: `https://joinscythe.com/` → dedicated Dover tenant `https://app.dover.com/jobs/scytherobotics`
- ATS: Dover careers
- Normal browser rendering reached the dedicated tenant (not a JS/challenge shell), identified Scythe Robotics, and showed: “No positions available at this time.”
- Implementation now reuses one transport session, follows tenant-scoped pagination links, retrieves every discovered tenant role detail, requires full rendered descriptions, and compares two complete snapshots.
- Focused adapter/routing checks: 4 passed, including paginated listings, full detail pages, stable rereads, and explicit-zero handling.
- Installation: a pip wheel install was blocked by the repository's pre-existing read-only `UNKNOWN.egg-info` artifact. The checkout package was copied into the clean isolated target `/tmp/scythe-robotics-installed-20261101` and imported successfully through that target for both rereads.
- Installed reread 1: `failed`, 0 jobs, network/timeout before discovery.
- Installed reread 2: `failed`, 0 jobs, network/timeout before discovery.
- Evidence: `evidence/installed-validation-20261101.json`
- Shared completion ledgers were not edited.

Terminal blocker: both installed normal-pipeline rereads failed before tenant discovery, so the browser-observed zero-opening state is insufficient to mark this integration complete.

Exact next step: from a runtime with outbound DNS/HTTPS access, rerun the installed normal pipeline twice against `https://app.dover.com/jobs/scytherobotics`. Require two successful identical snapshots; for an empty board, both successful snapshots must contain the official no-positions statement, and for non-empty boards every role must have a full rendered description.
