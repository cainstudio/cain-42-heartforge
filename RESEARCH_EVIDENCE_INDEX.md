# CAIN-42 HEARTFORGE × RSI-X — Research Evidence Index

**Status:** AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. FULL RSI: NOT ESTABLISHED. SECOND-ORDER RSI: NOT ESTABLISHED. THIRD-ORDER RSI: NOT ESTABLISHED. CRYPTON: EXPERIMENTAL RESEARCH. REAL-WORLD CRYPTOGRAPHIC BREAK: NOT ESTABLISHED.

## A. Benchmark V2
- [V2 result.json](crypton/reports/benchmark_v2/result.json)
- [V2 POST_BENCHMARK_AUDIT](crypton/reports/benchmark_v2/POST_BENCHMARK_AUDIT.md)
- [V2 METHOD_COMPARISON](crypton/reports/benchmark_v2/METHOD_COMPARISON.md)
- [V2 NEGATIVE_FINDINGS](crypton/reports/benchmark_v2/NEGATIVE_FINDINGS.md)

## B. Benchmark V3
- [V3 result.json](crypton/reports/benchmark_v3/result.json)
- [V3 PREREGISTRATION](crypton/reports/benchmark_v3/PREREGISTRATION.md)
- [V3 ANALYSIS](crypton/reports/benchmark_v3/ANALYSIS.md)

## C. Strict true-key retrospective
- [STRICT_TRUE_KEY_RETROSPECTIVE.md](crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE.md)
- [STRICT_TRUE_KEY_RETROSPECTIVE.json](crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE.json)

## D. Independent verification
- [verify_v3_retrospective.py](crypton/verify_v3_retrospective.py)
- [STRICT_TRUE_KEY_RETROSPECTIVE_VERIFIED.json](crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE_VERIFIED.json)
- [promotion_verifier.py](crypton/promotion_verifier.py)

## E. Causal ablations
- [CAUSAL_ABLATION.json](crypton/reports/benchmark_v3/CAUSAL_ABLATION.json)
- [benchmark_causal_ablation.py](crypton/benchmark_causal_ablation.py)
- [GENESIS_XI_METRIC_RECONCILIATION.md](GENESIS_XI_METRIC_RECONCILIATION.md)

## F. Promotion and rejection engine
- [promotion_engine.py](crypton/promotion_engine.py)
- [promotion_verifier.py](crypton/promotion_verifier.py)
- [test_promotion_engine.py](tests/test_promotion_engine.py)

## G. Knowledge inheritance
- [strategy_registry.json](crypton/research/strategy_registry/registry.json)
- [experiment_selector.py](crypton/experiment_selector.py)

## H. Lifecycle demonstration
- [run_lifecycle_demo.py](crypton/run_lifecycle_demo.py)
- [LIFECYCLE_DEMO.json](crypton/reports/benchmark_v3/LIFECYCLE_DEMO.json)

## I. Failed hypotheses
- [V2 NEGATIVE_FINDINGS](crypton/reports/benchmark_v2/NEGATIVE_FINDINGS.md)
- [GENESIS_VIII_RESULTS](GENESIS_VIII_RESULTS.md) (diversity_beam NOT SUPPORTED)
- [GENESIS_X_LIMITATIONS](GENESIS_X_LIMITATIONS.md)

## J. Reproduction instructions
```bash
python3 crypton/verify_v3_retrospective.py
python3 -m crypton.benchmark_causal_ablation
python3 crypton/run_lifecycle_demo.py
python3 tests/test_success_metrics.py
python3 tests/test_promotion_engine.py
python3 tests/test_crypton_v3_prereg.py
```

## K. Current RSI-X limitations
- No 3+ generation controlled improvement experiment. NOT TESTED.
- No cross-domain transfer. NOT TESTED.
- No new algorithm beat beam_ddt true-key baseline.
- Causal mechanism only partially supported.
- Promotion engine not wired into autonomous long-run scheduler.

## L. Future research experiments
- Refinement-only vs random-ranking+refinement full ablation with identical beam code.
- 3-generation frozen-vs-evolving preregistered experiment (equal compute).
- Separate-domain transfer task (preregistered).

## M. Genesis XII (lifecycle demo, negative improvement)
- [GENESIS_XII_FINAL_REPORT.md](GENESIS_XII_FINAL_REPORT.md)
- [GENESIS_XII_PREREGISTRATION.md](GENESIS_XII_PREREGISTRATION.md)
- [GENESIS_XII_INHERITANCE_AUDIT.md](GENESIS_XII_INHERITANCE_AUDIT.md)
- [Genesis XII raw results](crypton/reports/genesis_xii/results.json)
- [GENESIS_XII_INDEPENDENT_FORENSIC_AUDIT.md](GENESIS_XII_INDEPENDENT_FORENSIC_AUDIT.md)

## N. Genesis XIII (audit/bottleneck artifacts, negative result)
- [GENESIS_XIII_FINAL_REPORT.md](GENESIS_XIII_FINAL_REPORT.md)
- [GENESIS_XIII_GENESIS_XII_AUDIT.md](GENESIS_XIII_GENESIS_XII_AUDIT.md)
- [GENESIS_XIII_DISCOVERY_BOTTLENECK.md](GENESIS_XIII_DISCOVERY_BOTTLENECK.md)
- [Genesis XIII raw results](crypton/reports/genesis_xiii/results.json)

## O. Publication
- [GITHUB_PUBLICATION_AUDIT.md](GITHUB_PUBLICATION_AUDIT.md)
- [GITHUB_PUBLICATION_STATUS.json](GITHUB_PUBLICATION_STATUS.json)
- [GITHUB_PUBLICATION_RUNBOOK.md](GITHUB_PUBLICATION_RUNBOOK.md)

## P. Genesis XVI (DSL synthesis demo)
- [DSL synthesis report](crypton/reports/dsl_synthesis/REPORT.md)
- [DSL synthesis summary](crypton/reports/dsl_synthesis/summary.json)
- [DSL synthesis raw records](crypton/reports/dsl_synthesis/raw_records.jsonl)
- [DSL synthesis code](crypton/dsl_synthesis.py)

## Q. Genesis XVII (matched 3-arm inheritance pilot)
- [Genesis XVII preregistration](crypton/reports/genesis_xvii/GENESIS_XVII_PREREGISTRATION.md)
- [Genesis XVII forensic audit](crypton/reports/genesis_xvii/GENESIS_XVII_FORENSIC_AUDIT.md)
- [Genesis XVII report](crypton/reports/genesis_xvii/REPORT.md)
- [Genesis XVII summary](crypton/reports/genesis_xvii/summary.json)
- [Genesis XVII raw A](crypton/reports/genesis_xvii/raw_A_frozen.jsonl)
- [Genesis XVII raw B](crypton/reports/genesis_xvii/raw_B_evolving_inheritance.jsonl)
- [Genesis XVII raw C](crypton/reports/genesis_xvii/raw_C_evolving_no_inheritance.jsonl)

## R. Genesis XVIII (adaptive knowledge pilot)
- [Prereg](crypton/reports/genesis_xviii/GENESIS_XVIII_PREREGISTRATION.md)
- [Report](crypton/reports/genesis_xviii/REPORT.md)
- [Summary](crypton/reports/genesis_xviii/summary.json)
