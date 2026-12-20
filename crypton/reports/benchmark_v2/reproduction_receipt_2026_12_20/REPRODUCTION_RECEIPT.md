# CRYPTON Benchmark V2 Reproduction Receipt (2026-12-20)

**Scope:** Local independent reproduction/verification check of the preregistered 3-seed ToySPN benchmark (V2).  
**Not a claim of real-world cryptographic break. Not independent external replication.**

## Source (frozen)
- Repo: cainstudio/cain-42-heartforge
- Branch: `research/crypton-genesis-vi`
- Commit: `8cdbdc2be56f557910f1d0ee2120d909f2a26b1d`
- Preregistration: `crypton/reports/benchmark_v2/PREREGISTRATION.md`
- Original result: `crypton/reports/benchmark_v2/result.json`

## Checks performed (local, CPU, Python 3.14.4)
1. Original manifest+recalculation verifier (`python3 crypton/verify_benchmark_v2.py`): **PASS** (`manifest_ok=true`, `recalc_mismatches=[]`).
2. Fresh reproduction run (`python3 -m crypton.benchmark_v2`) in clean copy: **COMPLETED**.
3. Comparison original vs reproduced: **identical except runtime/timestamp** (`execution.timestamp_end_unix`, `execution.elapsed_seconds`, per-run runtime fields).
4. Reproduced artifact verifier: **PASS**.

## Reproduced aggregate metrics (identical)
- baseline_random_budget: mean 0.1333, per-seed [0.1,0.2,0.1], CI95 [0.0579,0.2087]
- cand_ddt_guided: mean 0.0333, per-seed [0.0,0.1,0.0], CI95 [-0.0421,0.1087]
- cand_beam_ddt: mean 0.3000, per-seed [0.4,0.3,0.2], CI95 [0.1694,0.4306]
- ablation_ddt_no_beam: mean 0.2333, per-seed [0.3,0.3,0.1], CI95 [0.0825,0.3841]

## Conclusion
Reproduction confirms the published V2 ToySPN numbers are reproducible in this environment. Scientific conclusion unchanged: **INCONCLUSIVE / weak exploratory toy signal** (small sample, CI overlap); `cand_ddt_guided` worse than baseline; no real-world cryptographic break claim.
