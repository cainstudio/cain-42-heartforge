"""Linear Approximation Table for 4-bit S-box (educational)."""
from __future__ import annotations
from typing import List, Tuple
from crypton.mathematical_foundations.sbox import parity

def dot(a: int, b: int) -> int:
    return parity(a & b)

def build_lat(sbox: Tuple[int, ...]) -> List[List[int]]:
    n = len(sbox)
    # LAT[a][b] = sum_x (-1)^(a.x ^ b.S(x)) = 2*n - 2*distance; common form uses bias count
    table = [[0]*n for _ in range(n)]
    for a in range(n):
        for b in range(n):
            total = 0
            for x in range(n):
                if dot(a, x) == dot(b, sbox[x]):
                    total += 1
            table[a][b] = total - (n // 2)  # bias from 8 for 4-bit
    return table

def max_nontrivial_bias(lat: List[List[int]]) -> Tuple[int,int,int]:
    best = (0,0,0)
    n = len(lat)
    for a in range(n):
        for b in range(n):
            if a == 0 and b == 0:
                continue
            if abs(lat[a][b]) > abs(best[2]):
                best = (a,b,lat[a][b])
    return best
