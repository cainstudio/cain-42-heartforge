# CRYPTON Threat Model (Research / Defensive)

## Scope
CRYPTON is a **defensive, educational, and authorized** cryptographic research module inside HEARTFORGE/RSI-X. It supports mathematical experiments, toy-cipher cryptanalysis, implementation testing, and post-quantum concept study.

## Authorized targets
- Toy ciphers and deliberately weakened constructions defined in this repository.
- Small-parameter educational examples (toy RSA modulus, tiny LWE instance).
- Public/standard algorithm descriptions and local reference-style test vectors.
- Local source code in this repository.

## Explicitly out of scope / prohibited
- Attacking third-party systems or networks.
- Recovering private keys from real systems.
- Bypassing deployed encryption protections.
- Stealing credentials or accessing private communications.
- Any unauthorized cryptanalytic target.

## Threats considered (defensive)
- Incorrect cryptographic implementation patterns (non-constant-time claims not made; misuse patterns documented).
- Weak/misused constructions (repeating-key XOR, one-time signature key reuse).
- Parameter weakness (small RSA modulus, tiny LWE dimension).
- Protocol/implementation assumption failures (documented as counterexamples on toy targets).

## Assumptions
- Experiments run on local CPU (Python 3 stdlib only).
- Randomness uses local PRNG for toy demos where stated.
- No side-channel hardware measurement environment in this run.

## Evidence rule
A claim is accepted only with code + command + raw artifact + manifest hash + stated limitations. Toy-cipher results are **not** production breaks.
