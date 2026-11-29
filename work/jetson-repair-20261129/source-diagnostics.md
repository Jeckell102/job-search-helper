# Caterpillar feed parsing and source diagnostics

The staged patch covers one XML parser defect and two read-only input checks. It applies against the November 29 native-release predecessor. The running scraper has its own release process.

## Reproduced behavior

The Caterpillar parser inspected XML nodes containing job elements. On a two-posting feed it extracted the first posting from the parent, lost the second posting, and returned a complete inventory. The candidate reads each posting element. A regression test through the normal fetch entry point checks both requisition IDs and their associated descriptions. The test fails on the predecessor and passes with the patch.

The diagnostic reads an existing cycle in read-only SQLite mode and compares the saved source with the two installed source guards. It reports a mismatch for source verification only. It excludes blocked or inactive rows and partial rows that report access restrictions, redirects returning 404/410, or a timeout. It cannot start a repair, edit a URL, or issue a fetch.

The November 29 check covered 801 active companies in cycle CYC-2C71F89996F6. Both the Caterpillar and Dematic guards reject the saved inputs. Caterpillar's fallback timed out. The diagnostic returned one source-verification finding for Dematic's country-filtered KION SCS URL. Dropping its country filters could change the jobs returned. Neither company was among the 13 tracked wrapper repairs.

## Verification and remaining work

All six focused offline tests passed against the isolated candidate. The read-only replay above did not increase the number of complete inventories. Caterpillar still needs verification of the configured source, current public feed, and full descriptions. Dematic still needs verification of the employer and country scopes. No live repair or production deployment was performed for these two companies.

Run the following in an isolated checkout at the matching predecessor, with the project dependencies installed.

```sh
patch -p1 < work/jetson-repair-20261129/source-diagnostics.patch
PYTHONPATH=src python -m pytest -q tests/test_caterpillar.py tests/test_source_input_diagnostics.py
PYTHONPATH=src python -m job_search_helper.source_input_diagnostics /path/to/state.db CYC-2C71F89996F6
```
