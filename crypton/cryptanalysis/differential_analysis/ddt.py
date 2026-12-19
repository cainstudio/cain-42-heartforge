"""Difference Distribution Table for 4-bit S-box (educational)."""
from __future__ import annotations
from typing import List, Tuple

def build_ddt(sbox: Tuple[int, ...]) -> List[List[int]]:
    n = len(sbox)
    table = [[0] * n for _ in range(n)]
    for x in range(n):
        for dx in range(n):
            dy = sbox[x] ^ sbox[x ^ dx]
            table[dx][dy] += 1
    return table

def max_nontrivial_bias(ddt: List[List[int]]) -> Tuple[int,int,int]:
    # returns (dx, dy, count)
    best = (0,0,0)
    n = len(ddt)
    for dx in range(1, n):
        for dy in range(1, n):
            if ddt[dx][dy] > best[2]:
                best = (dx, dy, ddt[dx][dy])
    return best
