# Amphenol Aerospace — COMP-0490 checkpoint

Status: blocked; not counted complete.

The official employer-scoped source is the AcquireTM board at
`https://amphenol-aerospace.acquiretm.com/home.aspx`. The adapter is pinned to
the unfiltered board and has focused coverage for ASP.NET pagination, listing
reconciliation, JSON-LD identity, and HTML description extraction.

On 2026-11-01, the installed normal pipeline was run twice. Both rereads
returned `partial` with `AcquireTM total changed or pagination repeated` and
zero installed jobs. A direct diagnostic observed 41 advertised listings,
with 25 on page 1 and 16 on page 2, but that observation was not stable through
the normal pipeline twice. The company is therefore not complete and must not
be added to completion ledgers.

On the resumed run, the focused test suite passed `6 passed`. The adapter's
Playwright wait call was corrected to pass the previous body via the current
`arg=` API. A clean source-target copy was used as the installed runtime at
`/tmp/amphenol-aerospace-installed-20261101-src-v2`; ordinary package install
remains blocked by the checkout's pre-existing read-only `UNKNOWN.egg-info`.

The two resumed installed rereads reached the official board but both returned
`partial` with `AcquireTM total changed or pagination repeated` and zero jobs.
A direct read-only diagnostic confirmed the exact failure: page 1 advertised
41 positions and returned 25 IDs; the page-2 postback returned the same 25 IDs
(25-ID overlap), still advertised 41, and left the page-2 control present.

Focused tests: `6 passed` (`tests/test_acquiretm.py`).

Precise next step: from a network-enabled browser session, determine why the
AcquireTM page-2 postback returns the page-1 cohort (server-side pagination
defect/session behavior versus required postback state), then update the
adapter only after reproducing a verified 25+16 split. Re-run the installed
normal pipeline twice and require 41 unique same-board IDs plus full JSON-LD
descriptions on both passes before counting Amphenol Aerospace complete.
