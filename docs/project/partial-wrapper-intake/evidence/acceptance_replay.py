"""Run the candidate's normal terminal intake, request reader and card with no network."""
import sys


def offline(event, args):
    if event.startswith("socket.") or event in {"subprocess.Popen", "os.system"}:
        raise RuntimeError("Network and subprocesses are disconnected for this replay")


sys.addaudithook(offline)

from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[2]
CANDIDATE = ROOT / "work/partial-wrapper-intake-a0eaf35b/candidate"
for path in (CANDIDATE, CANDIDATE / "src", CANDIDATE / "dev/wrapper-coder/tools", CANDIDATE / "tests"):
    sys.path.insert(0, str(path))

from job_search_helper import cli
from job_search_helper.company_repair_shadow import _load_cycle, _read
from job_search_helper.engine import Engine, State
from job_search_helper.ordinary_wrapper_queue import current_company_controls, read_partial_cases, record
from job_search_helper.partial_wrapper_intake import supply_evidence
from job_search_helper.sqlite_repository import SQLiteRepository
from monitoring_dashboard.contract import normalize
from monitoring_dashboard.render import render
from monitoring_dashboard.repair_queue_probe import KEYS, read_partial_counts
from sheet_wrapper_rows import read_engineering_requests
from test_partial_wrapper_intake import checkpoint, employer


FULL = "CYC-F113C4713990"
SINGLE = "CYC-F6BE9CB64FA0"
TGW = "COMP-0525"


def disconnected_store(folder, companies):
    state_path = folder / "state.db"
    jobs_path = folder / "jobs.sqlite3"
    os.environ.update(STATE_DB_FILE=str(state_path), JOB_DB_FILE=str(jobs_path),
                      SPREADSHEET_ID="disposable", JOB_STORAGE_BACKEND="sqlite")
    assert cli.PROJECT_ROOT == CANDIDATE and not (CANDIDATE / ".env").exists()
    repo = SQLiteRepository(jobs_path, "disposable", initialize=True)
    repo.import_rows("Companies", enumerate(companies, 2))
    repo.set_meta("ready", "yes")
    return repo, State(state_path)


def render_card(state, repo):
    # The disconnected task queue is empty. The partial section uses the real
    # probe projection, then the same normalization and rendering as the card.
    counts = dict.fromkeys((*KEYS, "task_queued", "task_active", "task_blocked",
                            "task_other_holds", "task_awaiting_validation"), 0)
    counts["partials"] = read_partial_counts(state.connection, repo.db)
    stamp = datetime.now(timezone.utc)
    sample = {"status": "ok", "sampled_at": stamp.isoformat(), "interval_seconds": 60, "data": counts}
    view = normalize({"version": 1, "sources": {"repair_queue": sample}}, stamp)
    assert view["sources"]["repair_queue"]["status"] == "fresh"
    html = render(view, fixture=True)
    assert "Partial scan cases" in html and "Reasons for holds" in html
    assert len(html.encode()) <= 256 * 1024
    return counts["partials"], html


def saved_replay(folder):
    with _read(ROOT / ".state/state.db", 10) as source, _read(ROOT / ".state/jobs.sqlite3", 10) as jobs:
        cycles = [_load_cycle(source, key) for key in (FULL, SINGLE)]
        controls = current_company_controls(jobs)
        native = [(json.loads(raw), stamp) for raw, stamp in source.execute(
            "SELECT request,observation_sha256 FROM ordinary_wrapper_requests WHERE cycle_id IN (?,?)",
            (FULL, SINGLE))]
    partial_ids = {cid for cycle in cycles for cid, item in cycle["companies"].items() if item["stage"] == "partial"}
    rows = []
    for cid in sorted(partial_ids & controls.keys()):
        row = controls[cid].copy()
        for key in ("Claimed By", "Claim Token", "Claim Expires At"):
            row[key] = "present" if row[key] else ""
        rows.append(row)
    repo, state = disconnected_store(folder, rows)
    with closing(state), closing(repo):
        with state.connection:
            for request, stamp in native:
                record(state.connection, request, stamp)
        engine = Engine(repo, state)
        # A process stopped immediately after the durable save can recover on
        # the next sync, even if that sync belongs to a different company.
        state.save_cycle(cycles[0], partial_intake=True)
        assert state.connection.execute("SELECT cycle_id FROM pending_partial_intake").fetchall() == [(FULL,)]
        engine._sync_cycle(cycles[1])
        assert not state.connection.execute("SELECT 1 FROM pending_partial_intake").fetchone()
        current = current_company_controls(repo.db)
        cases = read_partial_cases(state.connection, companies=current)
        state.save_cycle(cycles[1], partial_intake=True)
        assert read_partial_counts(state.connection, repo.db) is None
        for cycle in cycles:
            engine._sync_cycle(cycle)
        assert read_partial_cases(state.connection, companies=current) == cases
        indexed = sorted(json.dumps(req, sort_keys=True) for req, _ in native)
        linked = sorted(json.dumps(occ["request"], sort_keys=True) for case in cases
                        for occ in case["occurrences"] if occ["request"])
        assert linked == indexed and len(indexed) == 14
        occurrences = [(o["cycle_id"], case["company_id"]) for case in cases for o in case["occurrences"]]
        assert len(occurrences) == len(set(occurrences)) == 288
        assert Counter(c for c, _ in occurrences) == {FULL: 287, SINGLE: 1}
        tgw, = [case for case in cases if case["company_id"] == TGW]
        assert len(tgw["occurrences"]) == 2
        counts, html = render_card(state, repo)
        assert counts["cases"] == 287 and counts["occurrences"] == 288 and counts["requests"] == 14
        listed = {(cycle, cid) for cycle, groups in counts["scans"].items()
                  for companies in groups.values() for cid in companies}
        assert listed == set(occurrences)
        assert all(cid in html for cid in (TGW, FULL, SINGLE))
        print("Saved observations:", json.dumps({k: v for k, v in counts.items() if k != "scans"}, sort_keys=True))
        return html


def fixture_replay(folder):
    first, second, similar, held = map(employer, ("COMP-0120", "COMP-0146", "COMP-0003", "COMP-0004"))
    held.update({"Scan State": "Blocked / Manual Review", "Automatic Retry?": "No"})
    rows = [first, second, similar, held]
    original = checkpoint(1, rows, examples=[second["Company ID"]])
    donor = checkpoint(2, [first], examples=[first["Company ID"]], scoped=True)
    for cycle in (original, donor):
        cycle["started_at"] = cycle["completed_at"]
    repo, state = disconnected_store(folder, rows)
    with closing(state), closing(repo):
        engine = Engine(repo, state)
        engine._sync_cycle(original)
        current = current_company_controls(repo.db)
        before = {c["company_id"]: c for c in read_partial_cases(state.connection, companies=current)}
        first_id = before[first["Company ID"]]["case_id"]
        assert before[first["Company ID"]]["status"] == "investigation"
        request_id = before[second["Company ID"]]["request_id"]
        request, = read_engineering_requests([{"request_id": request_id}])
        assert [c["company_id"] for c in request["cases"]] == [second["Company ID"]]
        assert before[held["Company ID"]]["reason_code"] == "manual_hold"
        state.save_cycle(donor)
        with state.connection:
            assert supply_evidence(state.connection, first_id, original["id"], current_company=first,
                                   evidence_cycle_id=donor["id"]) == request_id
        engine._sync_cycle(donor)
        request, = read_engineering_requests([{"request_id": request_id}])
        assert {c["company_id"] for c in request["cases"]} == {first["Company ID"], second["Company ID"]}
        assert all(any(o["evidence_id"] for o in c["occurrences"]) for c in request["cases"])
        current_cases = read_partial_cases(state.connection, companies=current)
        assert any(c["case_id"] == first_id and c["request_id"] == request_id for c in current_cases)
        assert any(c["company_id"] == similar["Company ID"] and c["status"] == "investigation"
                   and c["request_id"] is None for c in current_cases)
        engine._sync_cycle(original)
        engine._sync_cycle(donor)
        assert read_partial_cases(state.connection, companies=current) == current_cases
        counts, html = render_card(state, repo)
        assert counts["cases"] == 4 and counts["requests"] == counts["shared_requests"] == 1
        assert counts["holds"] == counts["investigations"] == 1
        assert all(row["Company ID"] in html for row in rows)
        print("Synthetic examples:", json.dumps({k: v for k, v in counts.items() if k != "scans"}, sort_keys=True))
        return html


if __name__ == "__main__":
    for name, replay in (("saved", saved_replay), ("fixture", fixture_replay)):
        with TemporaryDirectory() as directory:
            html = replay(Path(directory))
        (PROJECT / "evidence" / f"{name}-wrapper-card.html").write_text(html, encoding="utf-8")
