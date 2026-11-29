"""Index producer-stamped engineering observations in the scraper checkpoint transaction."""
import json
import re

from .wrapper_handoff import _ordinary_failure_request


def install(db):
    db.execute("""CREATE TABLE IF NOT EXISTS ordinary_wrapper_requests (
        cycle_id TEXT NOT NULL, company_id TEXT NOT NULL, source_revision TEXT NOT NULL,
        failure_fingerprint TEXT NOT NULL, observation_sha256 TEXT NOT NULL, request TEXT NOT NULL,
        PRIMARY KEY (cycle_id,company_id,source_revision,failure_fingerprint)
    )""")


FIELDS = ('cycle_id', 'company_id', 'source_revision', 'failure_fingerprint', 'category', 'evidence_code')


def record(db, request, observation):
    if not _ordinary_failure_request(request) or not isinstance(observation, str) or not re.fullmatch('[a-f0-9]{64}', observation):
        raise ValueError('A typed ordinary wrapper request and producer observation are required.')
    db.execute("""INSERT INTO ordinary_wrapper_requests
        (cycle_id,company_id,source_revision,failure_fingerprint,observation_sha256,request)
        VALUES (?,?,?,?,?,?) ON CONFLICT DO UPDATE SET observation_sha256=excluded.observation_sha256,
        request=excluded.request WHERE observation_sha256!=excluded.observation_sha256""",
        (request['cycle_id'], request['company_id'], request['source_revision'], request['failure_fingerprint'],
         observation, json.dumps(request, sort_keys=True)))


def present(db, request, observation):
    identity = tuple(request[key] for key in ('cycle_id', 'company_id', 'source_revision', 'failure_fingerprint'))
    row = db.execute("""SELECT observation_sha256,request FROM ordinary_wrapper_requests
        WHERE cycle_id=? AND company_id=? AND source_revision=? AND failure_fingerprint=?""", identity).fetchone()
    return row is not None and row[0] == observation and json.loads(row[1]) == request
