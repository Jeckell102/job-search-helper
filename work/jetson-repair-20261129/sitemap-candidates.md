# Crown Equipment and ATS Corporation sitemap candidates

These two patches were prepared independently of the Jetson workers. The ordinary repair tasks WRAP-d073d7ea60 (Crown) and WRAP-d3c81d75e1 (ATS) both paused during implementation without a verified source edit. Neither patch has a live inventory qualification or an installation receipt.

| Employer | Patch | Proposed behavior |
| --- | --- | --- |
| Crown Equipment | `crown-sitemap.patch` | Uses the existing SuccessFactors sitemap reader for the exact Crown board. Supports the main, 17West and TheGoods job paths. |
| ATS Corporation | `ats-sitemap.patch` | Implements the path classifier already called by the ATS-specific sitemap reader. Accepts the main, PA and Comecer job paths and preserves the numeric ID, including leading zeros. |

The shared reader checks each visible listing against the official sitemap, retrieves individual posting details and rereads sitemap membership before reporting a complete inventory. Both candidates passed the 60 shared adapter tests. The Crown candidate passed two employer regressions, and the ATS candidate passed five.

The regression inputs live in `dev/wrapper-coder/tools/sitemap-regressions/`. They cover complete and partial inventories, distinct posting identities, and the allowed ATS paths. To reproduce the offline checks, apply both patches to a disposable copy of the same source tree and run the following from its root using the project Python environment.

```sh
PYTHONPATH=src python -m pytest -q -o pythonpath= \
  tests/test_ats.py tests/test_successfactors.py \
  dev/wrapper-coder/tools/sitemap-regressions/crown_inventory_regression.py \
  dev/wrapper-coder/tools/sitemap-regressions/ats_sitemap_regression.py \
  dev/wrapper-coder/tools/sitemap-regressions/ats_job_path_regression.py
```

The current ordinary workflow lacks an enrolled live qualification profile for either request. Real employer evidence and a successful native release and retry are still required to report either ordinary repair as complete.
