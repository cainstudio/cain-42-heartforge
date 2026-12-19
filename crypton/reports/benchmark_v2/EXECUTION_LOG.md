# Execution Log

- Date (UTC): 2026-12-19
- Branch: research/crypton-genesis-iv
- Precheck: protected baseline PIDs 194352/194748 not running; memory available (~12Gi free reported).
- Command: `python3 -m crypton.benchmark_v2` (repo root: /tmp/opencode/heartforge)
- Config (preregistered): seeds=[0,1,2], budget=2048 guesses/instance, rounds=2, splits train=8/val=6/final_test=10, methods=baseline_random_budget,cand_ddt_guided,cand_beam_ddt,ablation_ddt_no_beam.
- Execution: completed in one process; exit 0.
- Artifacts written: `crypton/reports/benchmark_v2/result.json`, `crypton/reports/benchmark_v2/manifest_sha256.json`.
- No protected baseline artifacts modified. No protocol deviations.
