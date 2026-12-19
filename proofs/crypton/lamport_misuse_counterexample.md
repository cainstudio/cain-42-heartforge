# Counterexample / Proof Note: Lamport One-Time Signature Key Reuse

## Statement
**Claim (secure when used once):** A Lamport one-time signature scheme, when a key pair is used to sign exactly one message, reveals only the secret preimages selected by that message's hash bits.

**Counterexample (misuse):** If the same Lamport key pair is used to sign two distinct messages `m1 != m2`, then for every bit position `i` where `H(m1)_i != H(m2)_i`, the signer reveals both secret preimages `sk[i][0]` and `sk[i][1]`. An adversary who observes both signatures can then forge signatures for any message `m*` such that for every bit `i`, `H(m*)_i` equals `H(m1)_i` or `H(m2)_i` (i.e., all required preimages have been leaked).

## Assumptions
- Hash function `H` modeled as SHA-256 (concrete) / preimage-resistant for the one-time security argument.
- Toy implementation in `crypton/pq_lab.py` (256-bit hash => 256 bit positions).
- Same secret key reused for two different messages.

## Reproducible demonstration
Run `python3 experiments/run_all.py` and inspect `reports/pq_lab.json`:
- `lamport_one_time_misuse.sig1_valid == true`
- `lamport_one_time_misuse.sig2_valid == true`
- `lamport_one_time_misuse.bit_positions_where_both_secret_halves_exposed > 0`

## Practical significance
- This is a **real structural property** of one-time signatures (not a break of hash preimage resistance).
- It motivates one-time key management / stateful hash-based signatures (LMS/XMSS concepts) and stateless designs (SPHINCS+ concept) that manage this risk.
- Scope: toy demonstration; maps to well-known OTS property.

## Limitations
- Does not constitute a break of properly-used hash-based signature schemes.
- No formal machine-checked proof included; this is a structured mathematical argument + executable counterexample.
