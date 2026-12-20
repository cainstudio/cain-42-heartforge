# Proof/Counterexample Note: ToySPN Exhaustive Key Recovery (Authorized Toy Target)

## Statement
For the 16-bit ToySPN defined in `crypton/toy_ciphers.py` (4 rounds, 4-bit S-box, fixed permutation, 16-bit master key schedule), given >=1 known plaintext-ciphertext pairs `(p_i, c_i)` such that `E_k(p_i)=c_i`, the key can be recovered by exhaustive search over the 2^16 key space.

## Argument
- Key space size is 65536, which is trivially enumerable.
- For candidate key `k`, test predicate `P(k) := ∧_i (E_k(p_i) == c_i)`.
- The true key satisfies `P(k)`. With enough pairs, spurious keys are unlikely (block size 16 bits; 4-5 pairs used in demo).
- The implementation tests all 65536 keys and returns candidates satisfying all pairs.

## Evidence
- `reports/cryptanalysis.json` -> `spn_bruteforce_key_recovery`
- Fields: `keys_tested=65536`, `actual_key_found=true`, `unique_solution=true` (for the demo pairs)

## Practical significance
- Demonstrates why tiny key spaces are insecure.
- **Not applicable** to modern ciphers with 128/256-bit keys; exhaustive search is computationally infeasible there.

## Limitations
- Toy cipher, toy key size.
- No side channels, no algebraic shortcuts needed at this scale.
