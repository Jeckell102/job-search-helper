# Accepted deliverable package

These patches contain only the project-owned changes, from the first recorded exact preimage to the final validated version. The configured GitHub backup branch predates portions of the installed scraper and native host; applying this delta to an arbitrary older checkout is **not** supported. Use the exact full source/runtime base, validate each before SHA-256 in manifest.json, and run the included focused fixtures through the existing native release and task gates. The patches do not grant live installation or admission authority.

- scraper-and-native-host.patch: scraper evidence capture, live durable partial intake, exact request reader and native host reviewed Renesas correction; includes focused source tests and the immutable Renesas fixture.
- jetson-prestart-recovery.patch: apply only to the exact Jetson local-AI source preimages. Includes the bounded service-identity retry and durable prestart failure audit. The test_jetson_prestart_recovery.py harness runs against patched files in a sibling candidate directory.
- manifest.json: exact preimage/final source digests for verification and rollback planning; not an executable release authorization.

No operational database, private job records, OAuth material, binding secrets, raw logs, or disposable workspace snapshots are included. The actual terminal proof is in ../evidence/final-acceptance-summary.json.
