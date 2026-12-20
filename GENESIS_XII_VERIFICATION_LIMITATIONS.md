# Genesis XII Verification Limitations

- "Independent verifier" is decision-rule verification only (recomputes decision from evidence summary). It does NOT recalculate metrics from raw per-instance records, does NOT verify manifests/tests, does NOT run independent implementation.
- Evidence fields `manifest_verified`, `tests_passed`, `independent_verifier_ok` are hardcoded True in run_genesis_xii.py.
- No raw per-instance records saved; only aggregate means.
- Frozen control has 2 generations vs evolving 3 (prereg mismatch).
- Baseline reference (beam_ddt_reference 0.12, causal ablation impl) differs from V3 original beam_ddt (16%) and is a different implementation.
- Reproduction is numerically deterministic but not bit-identical (timestamps).
- No cross-domain transfer, no 3-gen improvement, no new strategy invention.
