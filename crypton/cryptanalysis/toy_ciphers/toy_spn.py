"""Toy 16-bit SPN cipher (authorized educational target).

NOT a real-world cipher. Deliberately small and weak for cryptanalysis demos.
Structure: 4 rounds, 4-bit S-box, bit permutation, XOR round keys.
"""
from __future__ import annotations
from typing import List, Tuple
from crypton.mathematical_foundations.sbox import apply_sbox, inverse_sbox

# Present-like 4-bit S-box (public, standard educational example)
SBOX: Tuple[int, ...] = (0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2)
INV_SBOX: Tuple[int, ...] = inverse_sbox(SBOX)

# Simple permutation over 16 bits (nibble-wise bit transpose style)
PERM = [0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15]
INV_PERM = [0]*16
for i,p in enumerate(PERM):
    INV_PERM[p] = i

def permute(state: int, table: List[int]) -> int:
    out = 0
    for i, p in enumerate(table):
        if (state >> i) & 1:
            out |= 1 << p
    return out

def key_schedule(master: int, rounds: int = 4) -> List[int]:
    # Toy schedule: rotate and XOR round constant (NOT secure, just deterministic)
    keys = []
    k = master & 0xFFFF
    for r in range(rounds + 1):
        keys.append(k & 0xFFFF)
        k = ((k << 3) | (k >> 13)) & 0xFFFF
        k ^= (r + 1) * 0x1111
        k ^= 0x00C3
    return keys

def encrypt_block(pt: int, master_key: int, rounds: int = 4) -> int:
    ks = key_schedule(master_key, rounds)
    st = pt & 0xFFFF
    for r in range(rounds - 1):
        st ^= ks[r]
        st = apply_sbox(st, SBOX)
        st = permute(st, PERM)
    # final round: no permutation
    st ^= ks[rounds - 1]
    st = apply_sbox(st, SBOX)
    st ^= ks[rounds]
    return st & 0xFFFF

def decrypt_block(ct: int, master_key: int, rounds: int = 4) -> int:
    ks = key_schedule(master_key, rounds)
    st = ct & 0xFFFF
    st ^= ks[rounds]
    st = apply_sbox(st, INV_SBOX)
    st ^= ks[rounds - 1]
    for r in range(rounds - 2, -1, -1):
        st = permute(st, INV_PERM)
        st = apply_sbox(st, INV_SBOX)
        st ^= ks[r]
    return st & 0xFFFF
