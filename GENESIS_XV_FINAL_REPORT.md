# Genesis XV Final Report

## Run (limited)
- 3 gens, 3 seeds [10,11,12], budget 2048, 4 arms, raw per-instance JSONL.
- Results (true-key mean): baseline 0.0167, frozen 0.0667, evolving_inheritance 0.0500, evolving_no_inheritance 0.0889, random_invention 0.0444.

## Findings
- No promoted candidate. No generational improvement.
- Inheritance did not improve outcomes vs no-inheritance.
- Verifiers A/B both ok=true on all raw record files.
- Strategy generation was limited operator-config family, not open-ended invention.

## Verdicts
- OPEN_ENDED_STRATEGY_GENERATION: NOT ESTABLISHED
- STRUCTURALLY_DISTINCT_STRATEGY_INVENTION: PARTIALLY_SUPPORTED (config-level structural variation only)
- INDEPENDENT_VERIFIER_AGREEMENT: ESTABLISHED (for this run)
- RAW_METRIC_RECONSTRUCTION: ESTABLISHED
- TAMPER_RESISTANCE: PARTIALLY_SUPPORTED
- MATCHED_COMPUTE: PARTIALLY_SUPPORTED
- VERIFIED_DISCOVERY: NOT ESTABLISHED
- INHERITANCE_CHANGES_FUTURE_DECISIONS: PARTIALLY_SUPPORTED (mechanical)
- CAUSAL_INHERITANCE_BENEFIT: NOT ESTABLISHED
- GENERATIONAL_PERFORMANCE_IMPROVEMENT: NOT ESTABLISHED
- IMPROVEMENT_ACROSS_INDEPENDENT_SEEDS: NOT ESTABLISHED
- CLEAN_CLONE_REPRODUCTION: PARTIALLY_SUPPORTED
- SECOND_ORDER_RSI: NOT ESTABLISHED
- THIRD_ORDER_RSI: NOT ESTABLISHED
- CROSS_DOMAIN_TRANSFER: NOT TESTED
