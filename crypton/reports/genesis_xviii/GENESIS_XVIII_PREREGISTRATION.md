# GENESIS XVIII Preregistration (Pilot)

## Hypothesis
H1 (primary): ADAPTIVE_INHERITANCE achieves higher mean final_test TRUE_KEY_SUCCESS than NO_INHERITANCE under matched compute.
Secondary: ADAPTIVE vs BLIND; ADAPTIVE vs RANDOM_KNOWLEDGE_SELECTION; ADAPTIVE vs FROZEN.

## Arms (5)
A FROZEN, B BLIND_INHERITANCE (always inherit best val), C ADAPTIVE_INHERITANCE (inherit only if best val > frozen baseline val + margin 0.0 else explore), D NO_INHERITANCE, E RANDOM_KNOWLEDGE_SELECTION.

## Protocol
- Toy SPN, make_split_v3, rounds=2. 3 gens, 4 candidates/gen/arm, 3 seeds [10,11,12] (pilot). Budget 2048/instance.
- Split per seed: train 8, validation 6, final_test 20 (untouched). Selection by validation only.
- Primary metric: TRUE_KEY_SUCCESS on final_test. Secondary: oracle/FP/failure/diversity.
- Raw per-instance JSONL saved. A+B verifiers.

## Failure/limits
Pilot only. No claim of replication if n small. No RSI claim.
