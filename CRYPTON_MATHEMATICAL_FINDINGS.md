# CRYPTON Mathematical Findings (Authorized Toy Scope)

All findings below are on **toy/deliberately weakened/local** targets only. They are not real-world cryptographic breaks.

## 1. ToySPN (16-bit, 4-round) structural biases (supported by exhaustive enumeration)
- DDT max nontrivial entry: 10 (uniform ideal 1 for 4-bit S-box table entries context) — evidence: `reports/crypton_genesis/cryptanalysis.json` (`spn_ddt`).
- LAT max bias abs: 6/16 — evidence: `spn_lat`.
- Differential distinguisher signal observed for chosen dx=0x000b: max output-diff probability 0.01181 vs uniform 1/65536 (bias factor 774). This is a distinguisher signal, not a full key-recovery attack.

## 2. ToySPN exhaustive key recovery (counterexample to "secure at toy size")
- 16-bit key recovered uniquely from known plaintext-ciphertext pairs by exhaustive search (65536 keys). Evidence: `spn_bruteforce_key_recovery` (actual_key_found=true, unique_solution=true).
- Significance: demonstrates small key-space insecurity; not applicable to real 128/256-bit ciphers.

## 3. Repeating-key XOR weakness (partial/negative heuristic result)
- Frequency heuristic did **not** recover the exact key in this run (`key_recovered_correctly=false`). Evidence: `xor_frequency_recovery`.
- This is preserved as an honest negative/partial result (heuristic limitation / assumption mismatch), while the construction remains trivially weak in principle.

## 4. Toy RSA factorization
- Deliberately small modulus factored by trial division (success=true). Evidence: `toy_rsa_factorization`. Not applicable to real RSA.

## 5. Tiny LWE recovery (toy parameters)
- Tiny LWE instance (n=4,q=31,m=16, error bound 2) secret recovered by bounded-error exhaustive search. Evidence: `reports/crypton_genesis/pq_lab.json` (`toy_lwe_recovery`). Not applicable to real PQC parameters.

## 6. LLL short-vector demo
- LLL reduced a small 6-dim toy knapsack-style basis and produced a shorter basis. Evidence: `toy_lattice_lll`.

## 7. Lamport OTS key-reuse misuse counterexample
- Reusing a Lamport one-time key for two messages exposed both secret halves in 125/256 bit positions in the demo run, enabling forgery for messages consistent with revealed bits. Evidence: `lamport_one_time_misuse`, `proofs/crypton/lamport_misuse_counterexample.md`.

## 8. RSI-X scoped research-method comparison (single-seed)
- Adaptive memory-guided differential search vs random (same budget, 4 gens, budget 8/gen): adaptive overall best bias factor 2824 vs random 116. Evidence: `reports/crypton_genesis/rsix_research_loop.json`.
- Interpretation: scoped experimental signal only; not general RSI, not independent replication.

## Failed/negative/limited results
- XOR exact-key recovery heuristic failed.
- Hypothesis engine 10/10 "supported" used a weak threshold (>2/65536) — measurement limitation.
- No formal machine-checked proofs; no external replication.
