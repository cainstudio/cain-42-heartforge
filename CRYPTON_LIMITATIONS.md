# CRYPTON Limitations (Current)

- **No real-world cryptographic break demonstrated.** No third-party system targeted.
- Toy-cipher results apply only to self-defined toy constructions in this repo.
- No formal proofs of security for new constructions (none proposed as production).
- No post-quantum production implementation audited; only research scaffolding planned.
- No GPU/large-model mathematical reasoning training performed.
- RSI-X is not an open-ended mathematical inventor; candidate generation remains bounded.
- Single-machine local runs; no independent external replication.
- Passing tests/KATs is not proof of security.
- Benchmark v2 shows only tiny/noisy toy-scale differences; not evidence of a general cryptanalytic improvement.
- No SAT/SMT solver installed; "constraint-guided" methods are heuristic search baselines.


## Genesis IV specific limits
- Sampled bias estimator (4096 samples over 65536 plaintext space) is noisy; high variance across seeds.
- Only 3 seeds, 6 generations, budget 6 — small scale.
- Adaptive memory inheritance did NOT beat no-memory ablation (negative result).
- Transfer result ambiguous (operator generality vs knowledge transfer); direct==adapted.
- No second-order or third-order RSI demonstrated.
- No machine-checkable proof backend integrated (Lean/Z3 not installed/validated).
- No new mathematical theorem proved.
- No real-world cryptographic target.
