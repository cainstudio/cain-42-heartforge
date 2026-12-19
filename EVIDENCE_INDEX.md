# Evidence Index

## Verified in this workspace

| Artifact | What it shows | Status |
|---|---|---|
| `tests/test_heartforge.py` | 9 passed tests (config, autograd, transformer forward/backward, tokenizer, dataset, training smoke, invention mutation/validation) | PASS (local) |
| `reports/smoke/summary.json` | Real 2-step training run completed; loss computed before/after; checkpoint written | PASS (small smoke) |
| `reports/baseline_run/experiment_report.json` | Controlled baseline + 2 candidates, equal compute (20 steps, batch 2, seq 8, same seed), frozen baseline. Winner `cand_adam` beat baseline val loss (3.1985 vs 3.4017) | RUN (single-seed pilot) |
| `reports/baseline_run/baseline/summary.json` | Baseline model/training evidence (2944 params, eval before/after, sample) | RUN |
| `reports/baseline_run/candidates/*/summary.json` | Candidate run evidence | RUN |
| `reports/invention_v2_demo.json` | AST mutation/crossover produced 12 validated structurally distinct programs with behavior signatures/provenance (beyond fixed template hole-filling) | DEMO (bounded) |

## Not claimed / not completed
- Multi-seed statistical confidence / independent replication
- Independent final holdout benchmark (selection used val split)
- Frontier-scale training, GPU training, large datasets
- Autonomous open-ended RSI / AGI
- Remote GitHub publication verified in this turn (no `gh` auth flow used; no push claimed)
