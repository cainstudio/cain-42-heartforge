# CRYPTON Research Roadmap

## G0 (this branch, implemented)
- [x] Verify repo/experiment state before new work (Command 1).
- [x] Threat model, architecture, limitations, acceptance matrix.
- [x] Toy SPN/Feistel/XOR/toy-RSA constructions (authorized).
- [x] DDT/LAT + differential distinguisher + exhaustive 16-bit key recovery.
- [x] XOR frequency recovery experiment (honest result recorded).
- [x] Toy LWE recovery (tiny params) + LLL demo.
- [x] Lamport OTS misuse counterexample.
- [x] Hypothesis engine with evidence records.
- [x] RSI-X scoped research-method improvement loop (adaptive vs random).
- [x] Known-answer benchmark + SHA256 manifest + manifest verification.
- [ ] Independent external replication.
- [ ] Multi-seed RSI-X validation.

## G1 (next)
- SAT/SMT/CNF encoding for toy cipher key recovery (external solver optional).
- Branch-and-bound differential/linear characteristic search.
- Multi-seed statistical validation and confidence intervals.
- Side-channel simulation (Hamming-weight leakage model) on toy implementations.
- Public NIST PQC KAT harness comparison (reference vectors, local).

## G2 (future)
- Formal proof artifacts (SMT-LIB/Lean/Coq) for selected properties.
- Larger toy-cipher benchmarks and ablations.
- Model-assisted hypothesis generation with independent verification gate.
- Protocol composition analysis on toy protocols.
