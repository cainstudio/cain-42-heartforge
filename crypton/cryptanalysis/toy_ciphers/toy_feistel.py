"""Toy 16-bit Feistel cipher (authorized educational target).

NOT a real-world cipher. Deliberately small/weak for benchmark demos.
"""
from __future__ import annotations
from typing import List

SBOX4 = (0x6,0x4,0xC,0x5,0x0,0x7,0x2,0xE,0x1,0xF,0x3,0xD,0x8,0xA,0x9,0xB)

def f(round_input: int, subkey: int) -> int:
    # 8-bit input, 8-bit subkey
    x = (round_input ^ subkey) & 0xFF
    lo = SBOX4[x & 0xF]
    hi = SBOX4[(x >> 4) & 0xF]
    y = (hi << 4) | lo
    # small linear mixing
    y ^= ((y << 1) | (y >> 7)) & 0xFF
    return y & 0xFF

def key_schedule(master: int, rounds: int = 4) -> List[int]:
    k = master & 0xFFFF
    subs = []
    for r in range(rounds):
        subs.append(((k >> ((r*3) % 16)) | (k << (16 - ((r*3) % 16)))) & 0xFF)
        k = (k ^ ((r+1)*0x5D) ^ ((k << 5) & 0xFFFF)) & 0xFFFF
    return subs

def encrypt_block(pt: int, master_key: int, rounds: int = 4) -> int:
    l = (pt >> 8) & 0xFF
    r = pt & 0xFF
    subs = key_schedule(master_key, rounds)
    for i in range(rounds):
        l, r = r, l ^ f(r, subs[i])
    return ((l << 8) | r) & 0xFFFF

def decrypt_block(ct: int, master_key: int, rounds: int = 4) -> int:
    l = (ct >> 8) & 0xFF
    r = ct & 0xFF
    subs = key_schedule(master_key, rounds)
    for i in range(rounds-1, -1, -1):
        l, r = r ^ f(l, subs[i]), l
    return ((l << 8) | r) & 0xFFFF
