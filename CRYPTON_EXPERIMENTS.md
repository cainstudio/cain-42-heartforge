# CRYPTON Experiments (2026-12-19 run)

## Environment (measured)
- OS: Linux vultr 7.0.0-44-generic x86_64
- Python: 3.14.4 (stdlib only)
- CPU cores: 6
- RAM: 15Gi total; ~14Gi used at audit time (tight)
- GPU: none (no nvidia-smi)
- torch/numpy/transformers: not installed

## Command 1 verification (pre-execution)
- Repo: `/tmp/opencode/heartforge` (git), branch `main` at audit time, remote `origin https://github.com/cainstudio/cain-42-heartforge.git`.
- HEAD observed: `8c8ab6d Add completed baseline controlled-experiment evidence (CPU pilot)` (newer than expected `8c261ab...`; expected commit is an ancestor present in history).
- Working tree: untracked CRYPTON_* docs and `crypton/` skeleton (no tracked modifications).
- Existing baseline controlled-experiment artifacts present: `reports/baseline_run/experiment_report.json` (mtime 2026-12-19 02:17 UTC) and manifest.
- Two `python3 run_baseline.py` processes were active but pathological (PIDs 194352, 194748; D state; ~3h elapsed; 34-39% RSS each; started by prior command including `rm -rf reports/baseline_run`). No duplicate launched. Artifacts preserved; no overwrite performed.
- Another CRYPTON genesis run (`/root/cain-42-crypton-genesis/experiments/run_all.py`, PID 198946) was active during audit and completed; its artifacts were preserved and imported.
- Chronology discrepancy: system clock reported `Sat Dec 19 2026`; mission prompt stated start `2026-12-18`. Original timestamps preserved; discrepancy disclosed (not silently corrected).

## Executed command
```bash
python3 crypton_experiments/run_all.py
```
(also executed as `python3 experiments/run_all.py` in `/root/cain-42-crypton-genesis`)

## Results (from `reports/crypton_genesis/summary.json`)
- Benchmarks: 31/31 passed.
- Toy cryptanalysis:
  - XOR repeating-key frequency recovery: `key_recovered_correctly=false` (honest negative/partial result).
  - ToySPN exhaustive 16-bit key recovery: `actual_key_found=true`, `unique_solution=true`.
  - ToySPN differential distinguisher signal: `true` (max observed prob 0.01181 vs uniform 1/65536, bias factor 774).
  - ToySPN DDT max nontrivial entry: 10; LAT max bias abs: 6.
  - Toy RSA (small modulus) factorization: `success=true`.
- Post-quantum toy lab:
  - Tiny LWE secret recovered (n=4,q=31): `true`.
  - LLL demo: `true`.
  - Lamport OTS one-time key-reuse misuse counterexample: `true`.
- Hypothesis engine: 10/10 supported (threshold easy; see limitations).
- RSI-X research loop (single seed, 4 gens, budget 8/gen, rounds=4):
  - adaptive overall best bias factor: 2824
  - random overall best bias factor: 116
  - adaptive minus random: 2708
  - adaptive shows improvement over own gen0: true
  - adaptive beats random overall: true

## Evidence
- Raw: `reports/crypton_genesis/*.json`
- Manifest: `reports/crypton_genesis/evidence_manifest_sha256.json`
- Manifest verification: `reports/crypton_genesis/manifest_verification.json` (`ok=true`, 30 files)
- Proof notes: `proofs/crypton/`
