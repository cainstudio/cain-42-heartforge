# Genesis XVIII/XIX Forensic Reconciliation

## Reported results (from published summaries)
Genesis XVIII (seeds [10,11,12]): A_frozen 0.0444, B_blind_inheritance 0.0556, C_adaptive_inheritance 0.0611, D_no_inheritance 0.0833, E_random_knowledge 0.1056.
Genesis XIX (seeds [20,21,22]): A_frozen 0.0778, B_no_inheritance 0.0389, C_blind_inheritance 0.0722, D_adaptive_inheritance 0.0389, E_random_knowledge 0.0111.

## Reconciliation
- Metrics reconstructable from raw JSONL via verifiers A/B (ok=true for published files).
- Rankings are unstable across seed sets; variance dominates. Random went from best (0.1056) to worst (0.0111).
- Not comparable as pooled confirmatory result (different seed sets, different run). No evidence of stable policy superiority.
- Common limitations: 3-seed pilots, small candidate pool, config-level DSL, no cross-domain transfer.

## Status
HISTORICAL_RESULT_RECONSTRUCTION: PARTIALLY_SUPPORTED. EXPERIMENTAL_RELIABILITY: NOT ESTABLISHED (high variance).
