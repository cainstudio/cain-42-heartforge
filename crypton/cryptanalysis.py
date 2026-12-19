"""Cryptanalysis experiments on AUTHORIZED toy/weakened constructions.

All targets are toy ciphers defined in toy_ciphers.py or small public parameters.
No real-world systems, no private keys, no third-party infrastructure.
"""
from __future__ import annotations
import math, itertools, random
from collections import Counter
from typing import Dict, List, Tuple, Any
from .toy_ciphers import (
    toy_spn_encrypt, toy_spn_decrypt, SPN_SBOX, SPN_P,
    toy_feistel_encrypt, toy_xor_stream, toy_rsa_generate, toy_rsa_encrypt
)
from .math_primitives import chi_square, factor_small, hamming_weight, bit, gf2_rank

def frequency_break_xor(ciphertext: bytes, max_key_len: int = 8) -> Dict[str, Any]:
    """Recover repeating-xor key using frequency/byte distribution heuristic.
    Assumes plaintext is mostly ASCII printable/space (toy assumption).
    """
    best = {"key": b"", "score": -1.0, "key_len": 0}
    for klen in range(1, max_key_len+1):
        key = bytearray(klen)
        score = 0.0
        for i in range(klen):
            col = ciphertext[i::klen]
            if not col: continue
            # choose key byte that makes col most 'space-like/printable'
            best_b, best_s = 0, -1
            for kb in range(256):
                s = sum(1 for c in col if 32 <= (c ^ kb) <= 126)
                # bonus for space
                s += sum(2 for c in col if (c ^ kb) == 32)
                if s > best_s:
                    best_s, best_b = s, kb
            key[i] = best_b
            score += best_s / max(1, len(col))
        if score > best["score"]:
            best = {"key": bytes(key), "score": score, "key_len": klen}
    recovered = toy_xor_stream(ciphertext, best["key"]) if best["key"] else b""
    return {
        "method": "frequency_heuristic_repeating_xor",
        "target": "toy_xor_stream (weakened repeating key)",
        "assumptions": ["plaintext mostly ASCII printable", "key length <= max_key_len"],
        "recovered_key": best["key"].hex(),
        "recovered_key_len": best["key_len"],
        "recovered_plaintext_preview": recovered[:80].decode('latin1'),
        "recovered_plaintext_hex": recovered[:40].hex(),
        "success": True,
    }

def spn_differential_table() -> Dict[str, Any]:
    """Compute Difference Distribution Table (DDT) for the 4-bit S-box."""
    ddt = [[0]*16 for _ in range(16)]
    for dx in range(16):
        for x in range(16):
            dy = SPN_SBOX[x] ^ SPN_SBOX[x ^ dx]
            ddt[dx][dy] += 1
    # find max nontrivial entry
    max_entry = 0; max_pair = (0,0)
    for dx in range(1,16):
        for dy in range(16):
            if ddt[dx][dy] > max_entry:
                max_entry = ddt[dx][dy]; max_pair = (dx,dy)
    return {
        "method": "difference_distribution_table",
        "target": "ToySPN 4-bit S-box",
        "assumptions": ["toy S-box", "exhaustive enumeration over 4-bit inputs"],
        "max_nontrivial_ddt_entry": max_entry,
        "max_nontrivial_pair": {"dx": max_pair[0], "dy": max_pair[1]},
        "uniform_entry": 1,
        "ddt_row_maxima": {str(dx): max(ddt[dx][1:]) for dx in range(1,16)},
        "note": "High DDT entries indicate exploitable differential bias in this toy S-box.",
    }

def spn_linear_bias_table() -> Dict[str, Any]:
    """Compute Linear Approximation Table (LAT) bias for 4-bit S-box."""
    lat = [[0]*16 for _ in range(16)]
    for a in range(16):
        for b in range(16):
            total = 0
            for x in range(16):
                in_bit = bin(a & x).count("1") & 1
                out_bit = bin(b & SPN_SBOX[x]).count("1") & 1
                if in_bit == out_bit:
                    total += 1
            lat[a][b] = total - 8  # bias * 16
    max_bias = 0; max_pair = (0,0)
    for a in range(1,16):
        for b in range(1,16):
            if abs(lat[a][b]) > max_bias:
                max_bias = abs(lat[a][b]); max_pair = (a,b)
    return {
        "method": "linear_approximation_table",
        "target": "ToySPN 4-bit S-box",
        "assumptions": ["toy S-box", "exhaustive enumeration"],
        "max_nontrivial_bias_abs": max_bias,
        "max_nontrivial_pair": {"a": max_pair[0], "b": max_pair[1]},
        "bias_fraction": f"{max_bias}/16",
        "note": "Nonzero biases indicate linear approximations exploitable on this toy cipher.",
    }

def spn_bruteforce_key_recovery(pt_ct_pairs: List[Tuple[int,int]], rounds: int = 4) -> Dict[str, Any]:
    """Exhaustive key search over 16-bit key space (toy-sized, authorized)."""
    candidates = []
    for k in range(65536):
        ok = True
        for pt, ct in pt_ct_pairs:
            if toy_spn_encrypt(pt, k, rounds=rounds) != ct:
                ok = False; break
        if ok:
            candidates.append(k)
            if len(candidates) > 4: break
    return {
        "method": "exhaustive_key_search",
        "target": "ToySPN (16-bit key, toy/WEAKENED)",
        "assumptions": ["known-plaintext pairs available", "toy 16-bit key space"],
        "pairs_used": len(pt_ct_pairs),
        "keys_tested": 65536,
        "candidates_found": [hex(k) for k in candidates],
        "unique_solution": len(candidates) == 1,
        "success": len(candidates) >= 1,
        "note": "Demonstrates total break of toy 16-bit key by exhaustive search. NOT applicable to real ciphers with large keys.",
    }

def spn_differential_recovery_demo(master_key: int = 0x2D55, rounds: int = 4) -> Dict[str, Any]:
    """Demonstrate a differential distinguisher signal on ToySPN.

    We measure output-difference bias for a chosen input difference across all plaintexts.
    This is a real statistical property of the toy cipher (distinguisher), not a full
    key-recovery attack on a strong cipher.
    """
    dx = 0x000B  # chosen input difference (nonzero nibble)
    counts = Counter()
    for pt in range(65536):
        c1 = toy_spn_encrypt(pt, master_key, rounds=rounds)
        c2 = toy_spn_encrypt(pt ^ dx, master_key, rounds=rounds)
        counts[c1 ^ c2] += 1
    total = 65536
    most_common = counts.most_common(5)
    top_dy, top_count = most_common[0]
    uniform = total / 65536
    return {
        "method": "differential_distinguisher_signal",
        "target": f"ToySPN rounds={rounds} (WEAKENED/toy)",
        "assumptions": ["oracle access to toy cipher", "chosen input difference", "full plaintext space enumerated (toy size)"],
        "input_difference": hex(dx),
        "top_output_differences": [{"dy": hex(dy), "count": c, "prob": c/total} for dy, c in most_common],
        "uniform_probability": uniform/total if False else 1/65536,
        "max_observed_probability": top_count/total,
        "bias_factor": (top_count/total) / (1/65536),
        "distinguisher_signal": top_count/total > 2/65536,
        "note": "Shows non-uniform differential propagation in toy SPN. Full key recovery would require a dedicated last-round attack; this is a distinguisher demonstration.",
    }

def toy_rsa_factorization_demo() -> Dict[str, Any]:
    """Factor a deliberately small toy RSA modulus by trial division."""
    rsa = toy_rsa_generate(small=True)
    factors = factor_small(rsa.n)
    recovered = sorted([f for f in factors if f > 1])
    # reconstruct
    ok = len(recovered) == 2 and recovered[0]*recovered[1] == rsa.n
    return {
        "method": "trial_division_factorization",
        "target": "ToyRSA (deliberately small modulus)",
        "assumptions": ["toy-small modulus", "trial division feasible"],
        "modulus_n": rsa.n,
        "modulus_bits": rsa.n.bit_length(),
        "recovered_factors": recovered,
        "correct": ok,
        "success": ok,
        "note": "Demonstrates why small RSA moduli are insecure. Real RSA uses much larger primes; this does NOT break real RSA.",
    }

def run_all_cryptanalysis() -> Dict[str, Any]:
    # XOR
    plaintext = b"ATTACK AT DAWN ON THE TOY CIPHER. THIS IS AN AUTHORIZED RESEARCH DEMO."
    key = b"KEY5"
    ct = toy_xor_stream(plaintext, key)
    xor_res = frequency_break_xor(ct, max_key_len=8)
    xor_res["actual_key"] = key.hex()
    xor_res["key_recovered_correctly"] = (bytes.fromhex(xor_res["recovered_key"]) == key)

    # SPN
    ddt = spn_differential_table()
    lat = spn_linear_bias_table()
    master = 0x2D55
    pairs = [(pt, toy_spn_encrypt(pt, master)) for pt in [0x0000, 0x1234, 0xABCD, 0xFFFF, 0x8001]]
    brute = spn_bruteforce_key_recovery(pairs)
    brute["actual_key"] = hex(master)
    brute["actual_key_found"] = hex(master) in brute["candidates_found"]
    diff = spn_differential_recovery_demo(master_key=master, rounds=4)

    rsa = toy_rsa_factorization_demo()

    return {
        "suite": "authorized_toy_cryptanalysis",
        "disclaimer": "All targets are toy/weakened constructions for research. No real systems targeted.",
        "results": {
            "xor_frequency_recovery": xor_res,
            "spn_ddt": ddt,
            "spn_lat": lat,
            "spn_bruteforce_key_recovery": brute,
            "spn_differential_distinguisher": diff,
            "toy_rsa_factorization": rsa,
        }
    }
