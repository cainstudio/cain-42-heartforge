# Internal clean-checkout rerun (NOT independent external replication)

- Date: 2026-12-20
- Environment: clean git clone of `research/rsi-policy-selection-v2` in /tmp (same operator/session environment)
- Commands: recomputed SHA-256 manifest entries; recomputed per-generation means from raw_records.json; compared to summary.json and stored verification.json.
- Result: manifest_bad=[]; matches_summary=True; stored_verification_ok=True; records=700.
- Recomputed means: G0_frozen=0.07, G1_selected=0.11, G1_random_control=0.10, G2_frozen=0.12, G2_inherited_selected=0.16, G2_reselected=0.13, G2_random_control=0.11.

Status: INTERNAL REPRODUCTION CHECK PASS. Independent external replication: STILL 0 / PENDING.
