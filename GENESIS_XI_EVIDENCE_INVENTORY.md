# GENESIS XI Evidence Inventory

| Path | Purpose | Verification | Experiment | Published (git tracked) |
|---|---|---|---|---|
| `crypton/reports/benchmark_v2/result.json` | V2 raw results | Manifest+recalc in audit | V2 | YES |
| `crypton/reports/benchmark_v2/manifest_sha256.json` | V2 manifest | Present | V2 | YES |
| `crypton/reports/benchmark_v2/POST_BENCHMARK_AUDIT.md` | V2 recalculation/discrepancy audit | Manual/code | V2 | YES |
| `crypton/reports/benchmark_v2/METHOD_COMPARISON.md` | V2 method comparison | Manual | V2 | YES |
| `crypton/reports/benchmark_v2/NEGATIVE_FINDINGS.md` | V2 negatives | Manual | V2 | YES |
| `crypton/reports/benchmark_v3/result.json` | V3 raw results (oracle-match fields) | Manifest | V3 | YES |
| `crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE.json` | V3 strict true-key reconstruction | Recomputed by verifier (ok=true) | V3 retro | YES |
| `crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE_VERIFIED.json` | Verifier output | Script output (ok=true) | V3 retro | YES |
| `crypton/reports/benchmark_v3/CAUSAL_ABLATION.json` | Causal ablation raw/aggregate | Code rerunnable | Causal ablation | YES |
| `crypton/reports/benchmark_v3/LIFECYCLE_DEMO.json` | Lifecycle demo record | Script output | Inheritance demo | YES |
| `crypton/verify_v3_retrospective.py` | Independent retrospective verifier | Ran ok=true | V3 retro | YES |
| `crypton/benchmark_causal_ablation.py` | Causal ablation implementation | Ran | Causal ablation | YES |
| `crypton/promotion_engine.py` | Promotion decision engine | Unit tests PASS | Inheritance | YES |
| `crypton/promotion_verifier.py` | Independent promotion verifier | Unit tests PASS | Inheritance | YES |
| `crypton/experiment_selector.py` | Registry-consuming selector | Unit tests PASS | Inheritance | YES |
| `crypton/run_lifecycle_demo.py` | Lifecycle demo runner | Ran | Inheritance demo | YES |
| `crypton/success_metrics.py` | Strict metric classifier | Tests PASS | Measurement | YES |
| `crypton/research/strategy_registry/registry.json` | Strategy registry | Tests PASS | Inheritance | YES |
| `tests/test_promotion_engine.py` | Promotion/selector tests | PASS | Inheritance | YES |
| `tests/test_success_metrics.py` | Metric tests | PASS | Measurement | YES |
| `tests/test_crypton_v3_prereg.py` | Registry/prereg tests | PASS | V3 | YES |
| `GENESIS_XI_METRIC_RECONCILIATION.md` | 16% vs 12% reconciliation | Evidence-backed | Audit | YES (this commit) |

Negative/failed results preserved: V2 ddt_guided underperformance, V3 diversity_beam failure, V3 FP inflation, causal ablation showing no winner over beam_ddt.
