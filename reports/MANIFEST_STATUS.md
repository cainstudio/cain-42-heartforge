# Which hash lists are current (24 December 2026)

| List | State | Matching |
|---|---|---|
| `SHA256SUMS` (root) | **current**: every file in this repository; checked by `quick_verify.sh` | all |
| `reports/evolution_viii/`, `reports/crypton_genesis_iv/`, `reports/baseline_run/`, `crypton/reports/*/` | current for the run they describe | all |
| `reports/checksums.sha256`, `reports/manifest.json` | **historical**: the baseline of an earlier day | 42 of 71 |
| `reports/crypton_genesis/evidence_manifest_sha256.json` | **historical**: also lists 17 compiled Python files that were never published | 53 of 70 |
| `reports/crypton_genesis/evidence_manifest_sha256_original_workspace.json` | **historical**: the author's workspace, not this repository | 9 of 30 |

The historical lists do not verify and are kept as records. `reports/checksums.sha256` differs because the baseline run was repeated later and overwrote its result files (`reports/baseline_run/`), and because `README.md` and `recursive_improvement/experiment_loop.py` changed. The first baseline result files exist only in the git history, so **the numbers of that first run cannot be confirmed from the current files**.
