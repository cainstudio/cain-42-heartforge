"""Toy / deliberately weakened cryptographic constructions for AUTHORIZED research.

WARNING: These are intentionally small or weakened. They must NEVER be used for
real security. They exist to make cryptanalytic methods testable and reproducible.
"""
from __future__ import annotations
import hashlib, random
from dataclasses import dataclass
from typing import List, Tuple
from .math_primitives import modinv, is_probable_prime

# ---- ToySPN: 16-bit block, 4-bit S-box, 4 rounds (educational) ----
# S-box (bijective, small nonlinearity) - public/educational style
SPN_SBOX = [0x6, 0x4, 0xC, 0x5, 0x0, 0x7, 0x2, 0xE, 0x1, 0xF, 0x3, 0xD, 0x8, 0xB, 0xA, 0x9]
SPN_SBOX_INV = [SPN_SBOX.index(i) for i in range(16)]
# permutation over 16 bit positions (simple wire permutation)
SPN_P = [0,4,8,12, 1,5,9,13, 2,6,10,14, 3,7,11,15]
SPN_P_INV = [SPN_P.index(i) for i in range(16)]

def _sbox_nibble(x: int, sbox: List[int]) -> int:
    out = 0
    for i in range(4):
        nib = (x >> (i*4)) & 0xF
        out |= sbox[nib] << (i*4)
    return out & 0xFFFF

def _perm16(x: int, p: List[int]) -> int:
    out = 0
    for i in range(16):
        if (x >> i) & 1:
            out |= 1 << p[i]
    return out

def spn_key_schedule(master: int, rounds: int = 4) -> List[int]:
    # simple linear-ish schedule (deliberately weak for analysis)
    keys = []
    for r in range(rounds + 1):
        keys.append((master ^ (r * 0x9E37)) & 0xFFFF)
    return keys

def toy_spn_encrypt(pt: int, master_key: int, rounds: int = 4) -> int:
    ks = spn_key_schedule(master_key, rounds)
    x = pt & 0xFFFF
    for r in range(rounds):
        x ^= ks[r]
        x = _sbox_nibble(x, SPN_SBOX)
        if r != rounds - 1:
            x = _perm16(x, SPN_P)
    x ^= ks[rounds]
    return x & 0xFFFF

def toy_spn_decrypt(ct: int, master_key: int, rounds: int = 4) -> int:
    ks = spn_key_schedule(master_key, rounds)
    x = ct & 0xFFFF
    x ^= ks[rounds]
    for r in range(rounds-1, -1, -1):
        if r != rounds - 1:
            x = _perm16(x, SPN_P_INV)
        x = _sbox_nibble(x, SPN_SBOX_INV)
        x ^= ks[r]
    return x & 0xFFFF

# ---- ToyFeistel: 16-bit block, 8-bit Feistel, weak round function ----

def _feistel_f(right: int, round_key: int) -> int:
    # weak: linear xor + small sbox on nibbles
    x = (right ^ round_key) & 0xFF
    lo = SPN_SBOX[x & 0xF]
    hi = SPN_SBOX[(x >> 4) & 0xF]
    return ((hi << 4) | lo) & 0xFF

def toy_feistel_encrypt(pt: int, key: int, rounds: int = 4) -> int:
    l = (pt >> 8) & 0xFF
    r = pt & 0xFF
    for i in range(rounds):
        rk = ((key >> ((i % 2) * 8)) ^ (i * 0x5B)) & 0xFF
        l, r = r, l ^ _feistel_f(r, rk)
    return ((l << 8) | r) & 0xFFFF

def toy_feistel_decrypt(ct: int, key: int, rounds: int = 4) -> int:
    l = (ct >> 8) & 0xFF
    r = ct & 0xFF
    for i in range(rounds-1, -1, -1):
        rk = ((key >> ((i % 2) * 8)) ^ (i * 0x5B)) & 0xFF
        l, r = r ^ _feistel_f(l, rk), l
    return ((l << 8) | r) & 0xFFFF

# ---- Toy XOR stream cipher with short period (weak) ----

def toy_xor_stream(data: bytes, key: bytes) -> bytes:
    # repeating-key xor (deliberately weak)
    return bytes([data[i] ^ key[i % len(key)] for i in range(len(data))])

# ---- Toy RSA (small) for educational factorization demo ----

@dataclass
class ToyRSA:
    n: int
    e: int
    d: int
    p: int
    q: int

def toy_rsa_generate(small: bool = True) -> ToyRSA:
    # deliberately small primes for factorization demo ONLY
    if small:
        p, q, e = 3557, 3547, 65537
    else:
        p, q, e = 104729, 104723, 65537
    n = p*q
    phi = (p-1)*(q-1)
    d = modinv(e, phi)
    return ToyRSA(n=n, e=e, d=d, p=p, q=q)

def toy_rsa_encrypt(m: int, pub_n: int, pub_e: int) -> int:
    return pow(m, pub_e, pub_n)

def toy_rsa_decrypt(c: int, priv_d: int, pub_n: int) -> int:
    return pow(c, priv_d, pub_n)

# ---- Toy hash (NOT secure) for structure demo ----

def toy_hash64(data: bytes) -> int:
    # truncated sha256 for toy experiments (NOT a claim of weakness in SHA-256)
    return int.from_bytes(hashlib.sha256(data).digest()[:8], 'big')
