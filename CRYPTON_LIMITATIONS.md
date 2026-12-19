# CRYPTON Limitations

## Scientific / claim limits
- **AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. FULL RSI: NOT ESTABLISHED.**
- No real-world cryptographic break demonstrated. No third-party system targeted.
- All cryptanalysis targets are toy/deliberately weakened/tiny-parameter constructions defined locally.
- XOR frequency recovery failed to recover the exact key in this run (`key_recovered_correctly=false`) — an honest negative result showing heuristic limits.
- SPN "distinguisher signal" is not a full key-recovery attack on a strong cipher.
- Toy LWE recovery uses tiny parameters (n=4,q=31) feasible by exhaustive search; does not scale to real PQC parameters.
- LLL demo is small-dimension; not a break of real lattice schemes.
- Hypothesis engine marked 10/10 supported because the threshold (`max_prob > 2/65536`) is weak; this is a measurement limitation, not a strong discovery claim.
- RSI-X research loop is single-seed, scoped to one toy objective; not evidence of general recursive self-improvement or open-ended invention.
- No formal machine-checked proofs (Lean/Coq/SMT-LIB) produced.
- No independent external replication.

## Operational limits
- No SAT/SMT solver integrated.
- No side-channel hardware measurements.
- No live web literature crawl / citation verification.
- System memory was tight during audit (14Gi/15Gi used); two pathological pre-existing baseline runs were left untouched.

## Safety limits
- No offensive tooling for real systems. No key extraction from real targets. No guidance for attacking deployed systems.
- Experimental constructions must not be used for real security without independent expert review and formal analysis.
