# CRYPTON (CAIN-42)

## What CRYPTON is
CRYPTON is the mathematical/algorithmic discovery and toy-cryptanalysis research program inside `cain-42-heartforge`. It is **not** a real-world cryptographic attack system.

## Relationship
- **HEARTFORGE**: host research infrastructure, model/reasoning/experiment substrate.
- **CRYPTON**: mathematical discovery + authorized toy-cipher experiments + verification.
- **RSI-X**: separate research-strategy evolution system (`cain-42-rsi-x`) intended to propose/evaluate research mechanisms; cross-system integration is EXPERIMENTAL.

## Current scope (verified in-repo)
- Toy SPN/Feistel/XOR/RSA-tutorial primitives (`crypton/`).
- Benchmark V2/V3 toy-SPN experiments with raw records (`crypton/reports/benchmark_v3/`).
- Strict true-key retrospective and causal ablations.
- Genesis evidence/audit trail (XI–XXI docs in repo root).
- Evolution VIII governed runner + independent verifier (`evolution_viii/`, `cain42/governance.py`).

## Best verified/recorded results (toy only)
- V3 original strict true-key (retrospective): `cand_beam_ddt` 16% true-key (oracle 31%, FP 15%, n=100). Source: `crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE.json`.
- Causal ablation reference: `beam_ddt_reference` 12% true-key (oracle 24%, FP 12%). Source: `crypton/reports/benchmark_v3/CAUSAL_ABLATION.json`.
- Reconciliation: same metric definition, different implementation/run; not comparable as same-method run. Source: `reports/evolution_viii/BENCHMARK_RECONCILIATION.json` and `GENESIS_XI_METRIC_RECONCILIATION.md`.

## Negative/limiting results
- Oracle-success inflated by false positives in small key space (documented).
- No real-world cipher break. Toy 2-round 16-bit SPN only.
- Candidate improvements are confounded/small-sample unless isolated by ablation (see `EVOLUTION_VIII_REPORT.md`).

## Reproduce / verify
```bash
python3 -m compileall -q cain42 evolution_viii crypton tests
python3 tests/test_evolution_viii.py
python3 evolution_viii/reconcile_benchmarks.py
python3 evolution_viii/verifier.py --dir reports/evolution_viii
# governed rerun (synthetic only, requires auth):
python3 evolution_viii/runner.py --auth reports/evolution_viii/authorization.json --out reports/evolution_viii --seed 20261220 --budget 2048
```

## Status
- AGI: NOT ESTABLISHED
- RSI: EXPERIMENTAL
- LEVEL E: NOT ESTABLISHED
- Real-world cryptographic break: NOT ESTABLISHED / NOT CLAIMED
