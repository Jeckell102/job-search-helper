# Caterpillar checkpoint — 2026-11-01

Terminal outcome: blocked; not counted complete.

- Company: Caterpillar (`COMP-0238`)
- Official source: `https://careers.caterpillar.com/en/`
- Source type: Caterpillar's employer-owned custom HTML/XML careers portal
- Adapter/routing reused: `src/job_search_helper/caterpillar.py` plus `COMP-0238` dispatch in `ats.py`
- Focused validation: `2 passed` with `PYTHONPATH=src python -m pytest -q tests/test_caterpillar.py`
- Isolated source-target install/import: copied `src/job_search_helper` into `/tmp/caterpillar-installed-source-2bfd9T`; import and dispatch loaded successfully
- Normal package install attempt: blocked before installation by offline build-dependency resolution (`setuptools>=68`); retry with build isolation disabled then hit the pre-existing read-only `UNKNOWN.egg-info` artifact
- Browser source check: official home page loaded and exposed its own `JOBS` route plus current role cards/category counts; this confirms the first-party source but does not replace installed certification
- Installed reread 1: failed before discovery with `Careers page network/timeout failure; board discovery did not complete.`; `0` jobs
- Installed reread 2: same failure; `0` jobs
- Stable installed job count: not established
- Full descriptions: not observed because discovery failed before any posting was returned
- Counted complete: no

Precise next step: rerun the installed source-target adapter twice from a runtime with outbound DNS/HTTPS access to `careers.caterpillar.com`, require both runs to return the same complete US inventory with non-empty descriptions, then update the installed evidence and only then consider the completion ledger separately.
