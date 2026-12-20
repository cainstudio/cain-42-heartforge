"""Finite-field-adjacent helpers and S-box utilities (educational)."""
from __future__ import annotations
from typing import List, Tuple

def parity(x: int) -> int:
    return bin(x).count("1") & 1

def apply_sbox(state: int, sbox: Tuple[int, ...], nibble_bits: int = 4, n_nibbles: int = 4) -> int:
    mask = (1 << nibble_bits) - 1
    out = 0
    for i in range(n_nibbles):
        shift = i * nibble_bits
        nib = (state >> shift) & mask
        out |= sbox[nib] << shift
    return out

def inverse_sbox(sbox: Tuple[int, ...]) -> Tuple[int, ...]:
    inv = [0] * len(sbox)
    for i, v in enumerate(sbox):
        inv[v] = i
    return tuple(inv)
