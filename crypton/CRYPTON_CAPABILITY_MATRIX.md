# CRYPTON Capability Matrix (honest)

Snapshot date: 2026-12-19 (UTC). Branch: research/crypton-genesis-iv. Evidence-based only.

| Capability | Status | Evidence |
|---|---|---|
| Toy SPN (16-bit, 2-round) + encrypt/decrypt/vectors | IMPLEMENTED / TESTED | `crypton/toy_ciphers.py`, `tests/test_crypton_smoke.py` |
| DDT/linear analysis primitives | IMPLEMENTED / TESTED (smoke) | `crypton/cryptanalysis/*`, smoke tests |
| V1 toy experiment (single demo) | EXPERIMENTALLY_SUPPORTED (toy demo) | `crypton/reports/toy_spn_experiment/result.json` |
| V2 benchmark (multi-seed, equal budget, train/val/final split) | EXPERIMENTALLY_SUPPORTED (exploratory) | `crypton/reports/benchmark_v2/result.json` |
| V2 independent recalculation + manifest verification | IMPLEMENTED / TESTED | `crypton/verify_benchmark_v2.py`, `tests/test_verify_benchmark_v2.py` |
| V2 statistical conclusion | INCONCLUSIVE | beam-DDT exploratory signal; DDT-guided worse than random; small n, wide CIs |
| DDT-guided search outperforms random (toy) | NOT_ESTABLISHED (negative) | V2: 0.0333 vs 0.1333 mean |
| Beam DDT meaningful improvement | NOT_ESTABLISHED (inconclusive) | V2: 0.3000 vs 0.1333, but small sample/overlapping CIs |
| V3 preregistration/protocol | IMPLEMENTED (docs only) | `crypton/reports/benchmark_v3/*` |
| V3 execution | NOT RUN | — |
| Strategy registry (persistent, used by engine) | PARTIAL | `crypton/research/strategy_registry/*` (data/docs; not yet driving engine) |
| Mathematical discovery engine (general) | PARTIAL | primitives/toy modules exist; no general discovery loop proven |
| Algorithm invention (new, validated) | NOT_ESTABLISHED | no invention outperforming baseline on held-out tests with preregistered criteria |
| Cross-domain transfer | NOT_ESTABLISHED | — |
| First-order RSI (repeated algorithmic improvement) | NOT_ESTABLISHED | — |
| Second-order RSI (improved research strategy) | NOT_ESTABLISHED | — |
| Third-order RSI | NOT_ESTABLISHED | — |
| Independent external replication | NOT_ESTABLISHED | — |
| Real-world cryptographic break | NOT_ESTABLISHED | toy/authorized only |

## Declarations
AGI: NOT ESTABLISHED | RSI: EXPERIMENTAL | FULL RSI: NOT ESTABLISHED | SECOND-ORDER RSI: NOT ESTABLISHED | THIRD-ORDER RSI: NOT ESTABLISHED | CRYPTON: EXPERIMENTAL RESEARCH | REAL-WORLD CRYPTOGRAPHIC BREAK: NOT ESTABLISHED
