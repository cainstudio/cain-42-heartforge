# Limitations

- Toy 16-bit 2-round SPN only; deliberately weakened; **not** a real cipher.
- No real-world cryptographic break claim.
- Small sample: 3 seeds x 10 final-test instances; exploratory only.
- CIs wide/overlapping; no confirmatory statistical test; result is inconclusive.
- `cand_ddt_guided` underperformed baseline (negative result).
- Possible equivalent keys / false positives in 16-bit toy space (tracked).
- Heuristics are educational baselines, not SOTA cryptanalysis.
- No independent replication.
- Full-run environment was CPU-only Python 3.14 stdlib; no external solver baseline.
