# Genesis XX Preregistration (Pilot)

Committed before execution. Pilot only (3 paired seeds) due to compute; NOT adequately powered.

## Primary endpoint
TRUE_KEY_SUCCESS on untouched final_test (selected by validation only).

## Arms
A FROZEN_CONTROL, B NO_INHERITANCE, C BLIND_INHERITANCE, D ADAPTIVE_INHERITANCE, E RANDOM_KNOWLEDGE_SELECTION.

## Protocol
- Seeds [30,31,32] (new). 3 gens, 4 candidates/gen, budget 2048. Toy SPN make_split_v3.
- Split: train 8 val 6 final_test 20. Selection by validation only. Final test evaluated after selection for reporting.
- Paired seeds across arms. Raw per-instance JSONL. Verifiers A/B.

## Analysis
Per-arm mean best final_test, per-seed values. No significance claim (pilot).
