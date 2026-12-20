"""Mathematical primitives for cryptographic research (stdlib only).

Provides: integer/modular arithmetic, GF(2) linear algebra, small-rational LLL
(for toy lattice experiments), basic statistics. All deterministic.
"""
from __future__ import annotations
import math, random, hashlib
from fractions import Fraction
from typing import List, Tuple, Sequence

def egcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return (a, 1, 0)
    g, x, y = egcd(b, a % b)
    return (g, y, x - (a // b) * y)

def modinv(a: int, m: int) -> int:
    g, x, _ = egcd(a % m, m)
    if g != 1:
        raise ValueError(f"no inverse for {a} mod {m}")
    return x % m

def is_probable_prime(n: int, rounds: int = 16) -> bool:
    if n < 2: return False
    small = [2,3,5,7,11,13,17,19,23,29,31,37]
    for p in small:
        if n == p: return True
        if n % p == 0: return False
    # Miller-Rabin
    d, s = n-1, 0
    while d % 2 == 0:
        d //= 2; s += 1
    for a in [2,3,5,7,11,13,17]:
        if a >= n: continue
        x = pow(a, d, n)
        if x == 1 or x == n-1: continue
        ok = False
        for _ in range(s-1):
            x = (x*x) % n
            if x == n-1:
                ok = True; break
        if not ok:
            return False
    return True

def int_sqrt(n: int) -> int:
    if n < 0: raise ValueError
    x = int(math.isqrt(n))
    return x

def factor_small(n: int, limit: int = 200000) -> List[int]:
    """Trial division for small n (authorized toy use)."""
    factors = []
    d = 2
    while d * d <= n and d <= limit:
        while n % d == 0:
            factors.append(d); n //= d
        d = 3 if d == 2 else d + 2
    if n > 1:
        factors.append(n)
    return factors

# ---- GF(2) linear algebra ----

def gf2_rank(matrix: List[List[int]]) -> int:
    """Rank of matrix over GF(2). matrix is list of rows, each row list of bits."""
    if not matrix: return 0
    m = [row[:] for row in matrix]
    rows, cols = len(m), len(m[0])
    r = 0
    for c in range(cols):
        pivot = None
        for i in range(r, rows):
            if m[i][c] & 1:
                pivot = i; break
        if pivot is None: continue
        m[r], m[pivot] = m[pivot], m[r]
        for i in range(rows):
            if i != r and (m[i][c] & 1):
                m[i] = [(m[i][j] ^ m[r][j]) & 1 for j in range(cols)]
        r += 1
        if r == rows: break
    return r

def gf2_solve(A: List[List[int]], b: List[int]) -> List[int] | None:
    """Solve A x = b over GF(2). Returns one solution or None."""
    if not A: return []
    m = len(A); n = len(A[0])
    aug = [A[i][:] + [b[i] & 1] for i in range(m)]
    r = 0
    pivot_cols = []
    for c in range(n):
        pivot = None
        for i in range(r, m):
            if aug[i][c] & 1:
                pivot = i; break
        if pivot is None: continue
        aug[r], aug[pivot] = aug[pivot], aug[r]
        pivot_cols.append(c)
        for i in range(m):
            if i != r and (aug[i][c] & 1):
                aug[i] = [(aug[i][j] ^ aug[r][j]) & 1 for j in range(n+1)]
        r += 1
        if r == m: break
    # consistency check
    for i in range(r, m):
        if all(aug[i][j] == 0 for j in range(n)) and aug[i][n] == 1:
            return None
    x = [0] * n
    for i, c in enumerate(pivot_cols):
        x[c] = aug[i][n]
    return x

# ---- small LLL (rational) for toy lattice demos ----

def _dot(u, v): return sum(u[i]*v[i] for i in range(len(u)))
def _vsub(u, v): return [u[i]-v[i] for i in range(len(u))]
def _vscale(k, v): return [k*v[i] for i in range(len(v))]
def _vadd(u, v): return [u[i]+v[i] for i in range(len(u))]

def lll_reduce(basis: List[List[Fraction]], delta: Fraction = Fraction(3,4)) -> List[List[Fraction]]:
    """LLL reduction on row basis (small dimension). Returns reduced basis."""
    B = [row[:] for row in basis]
    n = len(B)
    if n == 0: return B
    m = len(B[0])
    def gram_schmidt(B):
        Bstar = [[Fraction(0)]*m for _ in range(n)]
        mu = [[Fraction(0)]*n for _ in range(n)]
        for i in range(n):
            Bstar[i] = B[i][:]
            for j in range(i):
                denom = _dot(Bstar[j], Bstar[j])
                mu[i][j] = _dot(B[i], Bstar[j]) / denom if denom != 0 else Fraction(0)
                Bstar[i] = _vsub(Bstar[i], _vscale(mu[i][j], Bstar[j]))
            mu[i][i] = Fraction(1)
        return Bstar, mu
    k = 1
    while k < n:
        Bstar, mu = gram_schmidt(B)
        # size reduce
        for j in range(k-1, -1, -1):
            if abs(mu[k][j]) > Fraction(1,2):
                r = round(float(mu[k][j]))
                B[k] = _vsub(B[k], _vscale(Fraction(r,1), B[j]))
                Bstar, mu = gram_schmidt(B)
        Bstar, mu = gram_schmidt(B)
        lhs = _dot(Bstar[k], Bstar[k])
        rhs = (delta - mu[k][k-1]*mu[k][k-1]) * _dot(Bstar[k-1], Bstar[k-1])
        if lhs >= rhs:
            k += 1
        else:
            B[k], B[k-1] = B[k-1], B[k]
            k = max(k-1, 1)
    return B

def shortest_vector_norm_sq(basis: List[List[int]]) -> int:
    """Return squared norm of shortest vector in LLL-reduced basis (toy heuristic)."""
    Bf = [[Fraction(x,1) for x in row] for row in basis]
    R = lll_reduce(Bf)
    best = None
    for row in R:
        n2 = sum(int(x)*int(x) for x in row)
        # row may be Fraction but should be integer-valued
        n2f = sum((float(x)**2) for x in row)
        val = int(round(n2f))
        if best is None or val < best: best = val
    return best if best is not None else 0

# ---- statistics ----

def mean(xs: Sequence[float]) -> float:
    return sum(xs)/len(xs) if xs else 0.0

def variance(xs: Sequence[float]) -> float:
    if len(xs) < 2: return 0.0
    m = mean(xs)
    return sum((x-m)**2 for x in xs)/(len(xs)-1)

def chi_square(observed: Sequence[int], expected: Sequence[float]) -> float:
    s = 0.0
    for o,e in zip(observed, expected):
        if e <= 0: continue
        s += (o-e)*(o-e)/e
    return s

def hamming_weight(x: int) -> int:
    return bin(x).count("1")

def bit(x: int, i: int) -> int:
    return (x >> i) & 1

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
