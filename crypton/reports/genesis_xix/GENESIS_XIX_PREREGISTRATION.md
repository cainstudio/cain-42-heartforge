# Genesis XIX Preregistration (Pilot)

Committed before execution. 3 seeds pilot (compute-limited), not definitive.

## Primary question
Can evidence-driven knowledge selection produce better final_test TRUE_KEY_SUCCESS than random selection and no inheritance under equal compute?

## Arms
A FROZEN_CONTROL, B NO_INHERITANCE, C BLIND_INHERITANCE, D ADAPTIVE_INHERITANCE, E RANDOM_KNOWLEDGE_SELECTION.

## Protocol
- Toy SPN, make_split_v3, 3 gens, 4 candidates/gen, seeds [20,21,22] (new seed set), budget 2048.
- Split: train 8, val 6, final_test 20. Selection by validation only.
- Primary: TRUE_KEY_SUCCESS on final_test. Secondary: oracle/FP/failure.
- Raw per-instance JSONL; A+B verifiers.

## Falsification
H1 not supported if ADAPTIVE <= NO_INHERITANCE or RANDOM on mean best final_test.
