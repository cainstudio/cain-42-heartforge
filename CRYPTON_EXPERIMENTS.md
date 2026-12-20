# CRYPTON Experiments

## 1) toy_spn_experiment (authorized toy target)
- Target: self-defined 16-bit toy SPN (not real cipher)
- Result: PASS_TOY_DEMO
- Evidence: `crypton/reports/toy_spn_experiment/result.json`, `manifest_sha256.json` (verified)
- Notes: roundtrip KAT, DDT/LAT non-uniformity, trivial 16-bit exhaustive key-search demo (authorized), differential observation demo. No real-world break.

## 2) toy_cipher_frozen_benchmark_v1 (authorized toy targets)
- Targets: self-defined toy SPN (4 rounds) and toy Feistel (4 rounds), 16-bit keys, frozen seed=20261219, 10 cases.
- Methods (equal budget 1024 key-evals/case): random_search; constraint_guided_search (heuristic beam/local search; no SAT/SMT solver installed); negative_control (constraint-guided against random-oracle outputs).
- Aggregate (10 cases): random 0/10 found; constraint_guided 1/10 found (correct); negative_control 0/10.
- Evidence: `crypton/reports/toy_benchmark_v1/benchmark_results.json`, `benchmark_spec.json`, `manifest_sha256.json` (verified).
- Limitations: tiny sample, tiny key space, heuristic (not SAT/SMT), no independent replication. Result is a small signal only, not a cryptanalytic break.
