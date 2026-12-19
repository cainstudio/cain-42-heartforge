# Experiment Protocol

- Branch: research/crypton-genesis-iv
- Command: `cd /tmp/opencode/heartforge && python3 -m crypton.benchmark_v2`
- Seeds: [0,1,2]
- Budget: 2048 guesses per instance
- Splits: train=8, validation=6, final_test=10 (deterministic, seed-derived)
- Rounds: 2 (deliberately weakened toy SPN)
- Selection rule: max validation success_rate then min guesses_mean (final_test NOT used)
- Artifacts: result.json, manifest_sha256.json, ENVIRONMENT.json, EXECUTION_LOG.md, ANALYSIS.md, LIMITATIONS.md, REPRODUCE.md, PREREGISTRATION.md, EXPERIMENT_PROTOCOL.md, ANALYSIS_PLAN.md, EXECUTION_READINESS.md
- Safety gate: do not run while protected baseline PIDs active or memory critically constrained.
