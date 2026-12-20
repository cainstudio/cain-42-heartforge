# Genesis XVII Forensic Audit (of Genesis XVI)

## Starting point
- Genesis XVI commit: 08a9aa072556f7bf92c43ae55b9bd08c60adb409 (research/crypton-genesis-vii)
- Artifacts: crypton/dsl_synthesis.py, crypton/run_dsl_synthesis_demo.py, crypton/reports/dsl_synthesis/*

## What the DSL can express
Constrained operator-config DSL over 4 primitives:
- seed_source: random | ddt_ranked
- seed_frac: 0.01,0.02,0.05,0.1
- refine_top: 4,8,12,16
- refine_mode: local_xor_delta | none
Total space 2*4*4*2=64 configs. Not open-ended program synthesis.

## Generation/mutation/dedup
- generate_candidates: evidence-driven seed (refinement if helpful) + mutation/random; ProgramArchive dedup by structural_hash.
- structural_hash = sha256 of 4 operator fields (16 hex chars). Identifies identical config, NOT semantic equivalence.
- execute_program composes seed selection + optional local_xor_delta refinement + random fallback.

## Genesis XVI results (3 seeds, 20 instances/seed, budget 2048)
6 candidates evaluated; true-key rates: 0.0167, 0.0833, 0.1000, 0.1167, 0.0333, 0.1167. No candidate promoted/verified as discovery.

## Supports verified discovery?
NO. No preregistered acceptance threshold, no held-out final-test separation beyond demo, no independent promotion gate applied.

## Must remain frozen
- DSL operator set (for this experiment version), benchmark (toy SPN, make_split_v3), seeds/budget protocol, metric TRUE_KEY_SUCCESS, verifiers A/B.

## Limitations
Config-level variation only; small n; no semantic equivalence checker; no cross-domain transfer.
