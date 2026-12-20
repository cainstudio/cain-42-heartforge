# CAIN Quick Verification (Level 1)

- Verdict: **PASS**
- Commit: `2030866ff3e660f3d0cac04016a53af8c2abe489`
- Elapsed: 0.01s (budget 5.0s)
- Within budget: True

## Checks
- [PASS] repo_identity: {"commit": "2030866ff3e660f3d0cac04016a53af8c2abe489", "branch": "research/cain-verify-quickcheck", "remote": "https://github.com/cainstudio/cain-42-heartforge.git"}
- [PASS] required_files: {"missing": [], "required": ["README.md", "CAIN42_RESEARCH_INDEX.md", "CRYPTON/README.md", "CAIN42_PUBLICATION_STATUS.json", "tools/validate_publication_status.py"]}
- [PASS] publication_status_json: {"keys": ["timestamp_utc", "scope", "repositories", "evidence_paths", "verification", "known_discrepancies"]}
- [PASS] evidence_manifests: {"manifests": [{"manifest": "reports/crypton_genesis_iv/manifest_sha256.json", "ok": null, "status": "NONSTANDARD_FORMAT", "note": "skipped (not simple path->sha256 map)"}, {"manifest": "reports/evolu
- [PASS] verifier_scripts_present: {"missing": []}
- [PASS] independent_recompute_performed: {"note": "manifests re-hashed from files; no self-reported PASS flag trusted"}

## Limits
- Integrity/readiness only; not scientific validation.
- No external replication claim.
