# CRYPTON Acceptance Matrix

| Deliverable | Status | Evidence |
|---|---|---|
| Command 1: verify current HEARTFORGE execution/state | PASS (local) | `CRYPTON_EXPERIMENTS.md` (Command 1 section); git log/status inspected; baseline artifacts inspected; running processes recorded |
| Do not launch duplicate controlled experiment | PASS | No new baseline run launched; two pre-existing D-state baseline processes recorded |
| Preserve existing results / logs | PASS | `reports/baseline_run/*` not overwritten; crypton run artifacts preserved in `reports/crypton_genesis/` |
| Chronology discrepancy disclosed | PASS | `CRYPTON_EXPERIMENTS.md` notes 2026-12-19 system clock vs 2026-12-18 mission prompt |
| CRYPTON research division structure | PARTIAL (runnable package + skeleton dirs present) | `crypton/`, `crypton_experiments/`, `data_crypton/`, `proofs/crypton/` |
| Mathematical foundations tools | IMPLEMENTED/TESTED (toy scope) | `crypton/math_primitives.py`, `tests/test_crypton_smoke.py`, `reports/crypton_genesis/benchmark.json` |
| Authorized cryptanalysis experiments | IMPLEMENTED/TESTED (toy targets only) | `crypton/cryptanalysis.py`, `reports/crypton_genesis/cryptanalysis.json` |
| Post-quantum research lab | IMPLEMENTED/TESTED (toy demos + assessment) | `crypton/pq_lab.py`, `reports/crypton_genesis/pq_lab.json` |
| Automated security/analysis tooling | PARTIAL (benchmark + manifest verify + hypothesis/counterexample pipeline) | `crypton/benchmark.py`, `crypton/verify.py`, `reports/crypton_genesis/manifest_verification.json` |
| RSI-X mathematical invention/research improvement | EXPERIMENTAL/SCOPED (single-seed) | `crypton/rsix_research.py`, `reports/crypton_genesis/rsix_research_loop.json` |
| Specialized mathematical reasoning models | NOT IMPLEMENTED (baseline only; no new model training) | limitation documented |
| Cryptographic security benchmark | PARTIAL (31 known-answer tests + toy experiment suite) | `reports/crypton_genesis/benchmark.json` |
| Stronger cryptographic systems (new constructions) | NOT ESTABLISHED (no production-ready construction proposed) | `CRYPTON_LIMITATIONS.md` |
| Formal verification (machine-checked) | NOT COMPLETED | proof notes only in `proofs/crypton/` |
| Independent external replication | NOT COMPLETED | — |
| GitHub publication (remote verified) | PENDING VERIFICATION (commit/push not yet confirmed in this report) | see final report |
| Offline evidence verifier / tamper tests | PARTIAL (manifest verify passed; existing heartforge verifier not re-run here) | `reports/crypton_genesis/manifest_verification.json` |

## Status labels used
IMPLEMENTED / TESTED / EXPERIMENTALLY VALIDATED / FORMALLY VERIFIED / INDEPENDENTLY REPLICATED / PARTIAL / BLOCKED / NOT TESTED.

## Genesis III addendum (2026-12-19)
| Deliverable | Status | Evidence |
|---|---|---|
| Protected baseline PID 194352 checked before expensive work | PASS (observed active; not touched) | `ps` observation recorded in report |
| Frozen benchmark v2 (dev/val/final_test, seeds, equal budget) | PASS (toy) | `crypton/benchmark_engine/benchmark_v2.py`, `crypton/reports/benchmark_v2/` |
| Negative control + CIs | PASS (toy) | results JSON includes random-oracle control, Wilson/normal CIs |
| Multiple-seed reproducibility | PASS (5 fixed seeds) | per-seed results in JSON |
| Untouched final-test evaluation | PASS (by protocol) | final_test split separated; no tuning loop |
| Measured research-method improvement over baseline | PARTIAL / INCONCLUSIVE | v2 == v1 on final test (2.0%); both slightly above random (0.0%) on tiny sample; not a validated improvement |
| RSI-X second-order improvement on research process | NOT ESTABLISHED | no measured second-order gain |
| SAT/SMT/real cryptanalysis | NOT COMPLETED | no solver installed; no real targets |
| Independent replication | NOT COMPLETED | 0 |


## Genesis IV (scoped, 2026-12-19)

| Gate | Status | Evidence |
|---|---|---|
| A. Mathematical discovery improvements | PARTIAL/EXPERIMENTAL | Structured search > random on toy SPN sampled bias metric (primary pass), but noisy/small scale |
| B. New research-method inventions | NOT ESTABLISHED | Fixed operator family only; no novel operator invention demonstrated |
| C. Multi-seed reproducibility | PARTIAL (3 seeds) | `reports/crypton_genesis_iv/summary.json` (seeds 0,1,2); not external replication |
| D. Unseen-problem generalization | PARTIAL | Transfer to Feistel showed delta over no-transfer; mechanism ambiguous (operator generality) |
| E. Cross-domain transfer | NOT ESTABLISHED (ambiguous) | `CRYPTON_CROSS_DOMAIN_TRANSFER.md`; direct==adapted; random-transfer control mixed |
| F. Research-method improvement across generations | NOT ESTABLISHED | Adaptive did not beat no-memory ablation (negative) |
| G. Retention of verified discoveries | PARTIAL | Memory ledger/artifacts persisted; inheritance benefit not proven |
| H. Counterexample-guided improvement | PARTIAL | Lamport misuse counterexample documented; no automated counterexample-guided synthesis loop |
| I. Independent verification | NOT COMPLETED (external) | Local manifest verification ok; no third-party run |
| J. Public evidence publication | PENDING VERIFICATION (this commit) | branch research/crypton-genesis-iv to be pushed and verified |

