"""Frozen toy-cipher benchmark (authorized, self-defined).

Targets are small, self-made toy ciphers/keys. NOT real-world crypto.
"""
from __future__ import annotations
import random
from dataclasses import dataclass, asdict
from typing import List, Dict, Any

@dataclass
class Case:
    case_id: str
    cipher: str
    rounds: int
    key: int
    pairs: List[Dict[str,int]]  # plaintext/ciphertext pairs
    key_bits: int

def make_frozen_benchmark(seed: int = 20261219) -> Dict[str, Any]:
    rng = random.Random(seed)
    cases: List[Case] = []
    # small 16-bit key toy SPN cases
    for i in range(6):
        key = rng.randrange(0, 0x10000)
        pairs = []
        for j in range(2):
            pt = rng.randrange(0, 0x10000)
            pairs.append({"pt": pt})
        cases.append(Case(case_id=f"spn4_{i}", cipher="toy_spn", rounds=4, key=key, pairs=pairs, key_bits=16))
    # 4-round toy feistel cases (16-bit key)
    for i in range(4):
        key = rng.randrange(0, 0x10000)
        pairs = []
        for j in range(2):
            pt = rng.randrange(0, 0x10000)
            pairs.append({"pt": pt})
        cases.append(Case(case_id=f"feist4_{i}", cipher="toy_feistel", rounds=4, key=key, pairs=pairs, key_bits=16))
    return {
        "benchmark": "crypton_toy_cipher_frozen_v1",
        "seed": seed,
        "note": "Authorized self-defined toy ciphers only. Not real-world cryptography.",
        "cases": [asdict(c) for c in cases],
    }
