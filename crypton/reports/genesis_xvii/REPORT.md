# Genesis XVII Report (Pilot)

## Preregistration
See `GENESIS_XVII_PREREGISTRATION.md` (committed before execution).

## Setup
- 3 arms (A frozen, B evolving+inheritance, C evolving-no-inheritance)
- 3 generations, 4 candidates/gen, 3 seeds [10,11,12], budget 2048
- Train/val/final_test split (8/6/20) per seed (make_split_v3)
- Primary metric: TRUE_KEY_SUCCESS on final_test (selected by validation)

## Results (best-by-validation candidate per generation)

| Arm | Gen1 test | Gen2 test | Gen3 test | Mean best test |
|---|---:|---:|---:|---:|
| A frozen | 0.0167 | 0.0833 | 0.0333 | 0.0444 |
| B evolving+inheritance | 0.0500 | 0.0833 | 0.0500 | 0.0611 |
| C evolving-no-inheritance | 0.0333 | 0.1333 | 0.0833 | 0.0833 |

## Interpretation (honest)
- No arm showed consistent generational improvement.
- C (no inheritance) outperformed B (inheritance) on mean best final_test (0.0833 vs 0.0611). **Inheritance did not help; causal inheritance benefit NOT ESTABLISHED.**
- B/C both above frozen mean, but pilot is small/high-variance and selection used validation (noisy).
- No verified algorithmic discovery promoted.

## Verification
- Verifiers A and B: ok=true for all raw arm files.
- Raw per-instance JSONL saved for all arms/seeds/generations/splits.

## Verdicts
- CONSTRAINED_DSL_SYNTHESIS: PARTIALLY_SUPPORTED
- STRUCTURAL_NOVELTY: PARTIALLY_SUPPORTED (config-hash distinctness only)
- SEMANTIC_NOVELTY: NOT ESTABLISHED
- VERIFIED_ALGORITHMIC_DISCOVERY: NOT ESTABLISHED
- EQUAL_COMPUTE_COMPLIANCE: PARTIALLY_SUPPORTED (4 candidates/gen/arm)
- RAW_METRIC_RECONSTRUCTION: ESTABLISHED
- INDEPENDENT_VERIFIER_AGREEMENT: ESTABLISHED
- TAMPER_RESISTANCE: PARTIALLY_SUPPORTED
- CLEAN_CLONE_REPRODUCTION: PARTIALLY_SUPPORTED
- INHERITANCE_CHANGES_FUTURE_DECISIONS: PARTIALLY_SUPPORTED (mechanical evidence flag)
- CAUSAL_INHERITANCE_BENEFIT: NOT ESTABLISHED (C > B)
- GENERATIONAL_PERFORMANCE_IMPROVEMENT: NOT ESTABLISHED
- COMPUTE_EFFICIENCY_IMPROVEMENT: NOT ESTABLISHED
- INDEPENDENT_SEED_REPLICATION: NOT ESTABLISHED (3-seed pilot)
- SECOND_ORDER_RSI: NOT ESTABLISHED
- THIRD_ORDER_RSI: NOT ESTABLISHED
- CROSS_DOMAIN_TRANSFER: NOT TESTED
