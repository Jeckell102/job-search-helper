"""A changed installed source requires independent engineering and validation."""
from hashlib import sha256
from pathlib import Path

from stale_wrapper_candidate import reference


def test_previous_edit_is_only_suggested_for_an_unchanged_target(tmp_path):
    paths = ['src/job_search_helper/ats.py', 'src/job_search_helper/other.py']
    original = b'def jobs():\n    return []\n'
    revised = b'def jobs():\n    return ["engineer"]\n'
    old_hash = sha256(original).hexdigest()
    new_hash = sha256(revised).hexdigest()
    metadata = {}
    for path, data in zip(paths, (original, b'def jobs(client):\n    return client.jobs()\n')):
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        metadata[Path(path).name] = {'sha256': sha256(data).hexdigest()}
    candidate = dict(task_id='WRAP-0000000001', verification={'receipt_ids': [1, 2, 3], 'manifest_sha256': 'f' * 64},
                     before=dict.fromkeys(paths, old_hash), after=dict.fromkeys(paths, new_hash),
                     source_bytes=dict.fromkeys(paths, revised))
    proof = reference(tmp_path, candidate, metadata)
    assert proof['prior_offline_receipt_ids'] == [1, 2, 3]
    assert '+    return ["engineer"]' in proof['paths'][paths[0]]['reference_diff']
    assert 'reference_diff' not in proof['paths'][paths[1]]
    # A reference does not change a current source or generate a verification receipt.
    assert (tmp_path / paths[0]).read_bytes() == original
