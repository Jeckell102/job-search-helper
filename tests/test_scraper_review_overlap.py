"""Run offline reviewer commands during an in-flight SQLite inventory fetch."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from threading import Event

from job_search_helper import cli
from job_search_helper.engine import Engine, State
from job_search_helper.inbox import InventoryInbox
from job_search_helper.repository import GoogleRepository, SCHEMAS
from job_search_helper.review_runtime import Runtime, main
from job_search_helper.sheet_profile import COMPACT_PROFILE, COMPACT_SCHEMAS
from job_search_helper.sqlite_repository import SQLiteRepository
from sheets_fixture import RangeSheets
from test_review_safe_resume import first_pass_job
from test_concurrent_review import job, publish, response
from test_fetch_pool import company, inventory


def scrape_fixture(root, fetching, release_fetch):
    def fetch(source, url, cid, name):
        fetching.set()
        assert release_fetch.wait(30)
        return inventory(cid, name, url)

    with cli.writer_lock(root / "scraper.lock"), \
         closing(SQLiteRepository(root / "jobs.sqlite3", "fixture")) as local, \
         closing(State(root / "state.db")) as state, \
         closing(InventoryInbox(root / "inventories.sqlite3", "fixture")) as inbox:
        engine = Engine(local, state, fetcher=fetch, inbox=inbox, error_log_path=root / "errors")
        cycle_id = engine.start_cycle()
        engine.resume_local(cycle_id)
        return state.cycle(cycle_id)["status"], len(local.read("Job History"))


def test_all_passes_and_two_first_pass_runs_progress_during_scrape(tmp_path):
    project = Path(__file__).resolve().parents[1]
    launcher = tmp_path / "job-search-reviewer"
    shutil.copy2(project / launcher.name, launcher)
    (tmp_path / "src").symlink_to(project / "src")
    interpreter = tmp_path / ".venv/bin/python"
    interpreter.parent.mkdir(parents=True)
    interpreter.symlink_to(sys.executable)

    queue = tmp_path / "review-queue"
    first = [job(key="first-a"), job(key="first-b")]
    second = [job(key="second-a", description="Deploy systems"),
              job(key="second-b", description="Support customers")]
    publish(queue, first, second)
    with closing(Runtime(queue)) as runtime:
        runtime.sync()
        seed_run = runtime.start(2)["run_id"]
        claimed = runtime.next(2, seed_run, 1)["items"][0]
        runtime.submit(2, seed_run, [response(claimed, 2, "ESCALATE")])

    fetching = Event()
    release_fetch = Event()

    with closing(SQLiteRepository(tmp_path / "jobs.sqlite3", "fixture", initialize=True)) as local:
        for tab in SCHEMAS:
            local.import_rows(tab, enumerate([company(0)] if tab == "Companies" else [], 2))
        local.set_meta("ready", "yes")

    def review(stage):
        def run(command, *args):
            result = subprocess.run(
                [str(launcher), command, "--pass", str(stage), "--local-only",
                 "--queue-dir", str(queue), *args],
                cwd=tmp_path, capture_output=True, text=True, timeout=20,
                env={**os.environ, "JOB_STORAGE_BACKEND": "sqlite"},
            )
            assert result.returncode == 0, result.stdout + result.stderr
            return json.loads(result.stdout)

        owner = run("start")["run_id"]
        item, = run("next", "--run-id", owner, "--limit", "1")["items"]
        decision = {1: "PASS", 2: "CLEAR_REJECT", 3: "Reject"}[stage]
        path = tmp_path / f"{owner}.jsonl"
        path.write_text(json.dumps(response(item, stage, decision)) + "\n")
        assert run("submit", "--run-id", owner, "--file", str(path))["saved"] == 1
        return owner, item["job_key"]

    with ThreadPoolExecutor(max_workers=5) as workers:
        scraper = workers.submit(scrape_fixture, tmp_path, fetching, release_fetch)
        try:
            assert fetching.wait(10)
            runs = list(workers.map(review, [1, 1, 2, 3]))
            assert len({owner for owner, key in runs}) == 4
            assert {key for owner, key in runs[:2]} == {"first-a", "first-b"}
        finally:
            release_fetch.set()
        assert scraper.result() == ("Complete", 1)


def test_live_review_controls_and_delivery_share_the_scrapers_database(tmp_path, monkeypatch):
    path = tmp_path / "jobs.sqlite3"
    queue = tmp_path / "review-queue"
    tables = {
        "Companies": [company(0)],
        "Job History": [first_pass_job(key) for key in ("a", "b")],
        "Job Evidence": [
            {"Job Key": key, "Source Hash": "source-1", "Job Description": "Complete posting."}
            for key in ("a", "b")
        ],
    }
    with closing(SQLiteRepository(path, "fixture", initialize=True)) as local:
        for tab in SCHEMAS:
            local.import_rows(tab, enumerate(tables.get(tab, []), 2))
        local.ensure_columns("Opportunities", ["Opportunity ID"])
        local.set_meta("ready", "yes")
        local.set_meta("sheets_profile", COMPACT_PROFILE)
    remote = GoogleRepository(RangeSheets(tables, schemas=COMPACT_SCHEMAS), "fixture",
                              schemas=COMPACT_SCHEMAS, min_request_interval=0)
    monkeypatch.setattr(cli, "get_remote_repository", lambda **kwargs: remote)
    monkeypatch.setattr("job_search_helper.runner._load_environment", lambda: None)
    monkeypatch.setenv("JOB_STORAGE_BACKEND", "sqlite")
    monkeypatch.setenv("JOB_DB_FILE", str(path))
    monkeypatch.setenv("STATE_DB_FILE", str(tmp_path / "state.db"))
    monkeypatch.setenv("SPREADSHEET_ID", "fixture")

    def command(action, stage, *args):
        output = StringIO()
        with redirect_stdout(output):
            assert main([action, "--pass", str(stage), "--queue-dir", str(queue), *args]) == 0
        return json.loads(output.getvalue())

    def decide(stage, owner, decision):
        item, = command("next", stage, "--run-id", owner, "--limit", "1")["items"]
        answers = tmp_path / f"{owner}.jsonl"
        answers.write_text(json.dumps(response(item, stage, decision)) + "\n")
        result = command("submit", stage, "--run-id", owner, "--file", str(answers))
        assert result["saved"] == 1
        return item["job_key"]

    fetching = Event()
    release_fetch = Event()

    with ThreadPoolExecutor(max_workers=1) as workers:
        scraper = workers.submit(scrape_fixture, tmp_path, fetching, release_fetch)
        try:
            assert fetching.wait(10)
            first, other_first, second, third = [
                command("start", stage)["run_id"] for stage in (1, 1, 2, 3)
            ]
            rejected = decide(1, first, "PASS")
            forwarded = decide(1, other_first, "RESCUE")
            assert rejected != forwarded
            assert decide(2, second, "ESCALATE") == forwarded
            assert decide(3, third, "Reject") == forwarded
            assert all(row["Added to Opportunities?"] == "No" for row in remote.read("Job History"))
        finally:
            release_fetch.set()
        assert scraper.result() == ("Complete", 3)
    with closing(SQLiteRepository(path, "fixture")) as local:
        rows = {row["Job Key"]: row for row in local.read("Job History")}
        assert len(rows) == 3
        assert rows[rejected]["Added to Opportunities?"] == rows[forwarded]["Added to Opportunities?"] == "No"
