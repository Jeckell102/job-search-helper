"""Replay two specified saved scans, with all diagnostic writes in a disposable ledger."""

from collections import Counter
import json
from pathlib import Path
import tempfile

from job_search_helper.company_events import source_revision
from job_search_helper.company_repair_checkpoint import project_saved_partial
from job_search_helper.company_repair_intake import RepairLedger, freeze_observation
from job_search_helper.company_repair_shadow import _company_rows, _frozen_company, _load_cycle, _read
from job_search_helper.ordinary_wrapper_queue import present


FULL = "CYC-F113C4713990"
SINGLE = "CYC-F6BE9CB64FA0"
TGW = "COMP-0525"


def main():
    state = Path(__file__).resolve().parents[4] / ".state"
    with _read(state / "state.db", 8) as db, _read(state / "jobs.sqlite3", 8) as jobs:
        frozen_runs = [_load_cycle(db, cycle_id) for cycle_id in (FULL, SINGLE)]
        current = _company_rows(jobs)[TGW]
        observations = []
        for cycle in frozen_runs:
            counts = Counter()
            indexed = {}
            for company, raw in db.execute(
                "SELECT company_id, request FROM ordinary_wrapper_requests WHERE cycle_id=?",
                (cycle["id"],),
            ):
                request = json.loads(raw)
                stamp = cycle["companies"][company].get("wrapper_observation_sha256")
                if company in indexed or not present(db, request, stamp):
                    raise ValueError("Duplicate or inconsistent engineering request")
                indexed[company] = request
            for company, item in cycle["companies"].items():
                if item.get("stage") != "partial":
                    continue
                projected, count, ref = project_saved_partial(cycle, company, item)
                if projected is None:
                    raise ValueError("Saved partial checkpoint unavailable")
                counts["verified_partial"] += 1
                if company in indexed:
                    counts["existing_request"] += 1
                elif item.get("outcome_source_fact"):
                    counts["unindexed_with_source"] += 1
                else:
                    counts["unindexed_missing_source"] += 1
                if company == TGW:
                    frozen = _frozen_company(company, item, current)
                    observations.append(freeze_observation(
                        cycle, frozen, item, projected, employer_scope=frozen["Company"],
                        evidence_refs=("native-cycle:" + cycle["id"], ref), positive_count=count,
                    ))
            print(cycle["id"], json.dumps(counts, sort_keys=True))
    with tempfile.TemporaryDirectory() as directory:
        ledger = RepairLedger(Path(directory) / "cases.sqlite3")
        ids = set()
        for observation in observations * 2:
            case = ledger.ingest(observation, current_source_revision=source_revision(current),
                                 current_company_name=current["Company"])
            ids.add(case.case_id)
        if len(ids) != 1:
            raise ValueError("TGW did not resolve to one case")
        occurrences = ledger.occurrences(ids.pop())
        if [item.cycle_id for item in occurrences] != [FULL, SINGLE]:
            raise ValueError("Replay lost or duplicated a TGW occurrence")
        print("TGW: one diagnostic case, two saved occurrences after replaying both twice")


if __name__ == "__main__":
    main()
