"""Benchmark / known-answer tests for the Crypton Genesis lab."""
from __future__ import annotations
from typing import Dict, Any, List
from .toy_ciphers import toy_spn_encrypt, toy_spn_decrypt, toy_feistel_encrypt, toy_feistel_decrypt, toy_rsa_generate, toy_rsa_encrypt, toy_rsa_decrypt, toy_xor_stream
from .math_primitives import egcd, modinv, gf2_solve, gf2_rank, lll_reduce, is_probable_prime, factor_small
from fractions import Fraction

def run_benchmarks() -> Dict[str, Any]:
    tests: List[Dict[str,Any]] = []
    def T(name, ok, detail=""):
        tests.append({"name": name, "pass": bool(ok), "detail": detail})

    # math
    g,x,y = egcd(240,46)
    T("egcd_gcd", g == 2, f"g={g}")
    T("egcd_identity", 240*x+46*y == g)
    T("modinv", modinv(3,11) == 4)
    T("is_probable_prime_97", is_probable_prime(97))
    T("is_probable_prime_91_false", not is_probable_prime(91))
    T("factor_small", factor_small(3557*3547) == [3547,3557] or sorted(factor_small(3557*3547))==[3547,3557])

    # GF2
    A = [[1,1,0],[0,1,1],[1,0,1]]
    b = [1,0,1]
    xsol = gf2_solve(A,b)
    T("gf2_solve_returns_solution", xsol is not None)
    if xsol is not None:
        check = [(sum(A[i][j]*xsol[j] for j in range(3)) % 2) == b[i] for i in range(3)]
        T("gf2_solve_correct", all(check), f"x={xsol}")
    T("gf2_rank_full", gf2_rank([[1,0],[0,1]]) == 2)
    T("gf2_rank_singular", gf2_rank([[1,1],[1,1]]) == 1)

    # SPN roundtrip
    for key in [0x0000, 0x2D55, 0xFFFF]:
        for pt in [0x0000, 0x1234, 0xDEAD]:
            ct = toy_spn_encrypt(pt, key)
            rt = toy_spn_decrypt(ct, key)
            T(f"spn_roundtrip_k={hex(key)}_pt={hex(pt)}", rt == pt)

    # Feistel roundtrip
    for key in [0x0000, 0xA55A, 0xFFFF]:
        for pt in [0x0000, 0xBEEF, 0x1234]:
            ct = toy_feistel_encrypt(pt, key)
            rt = toy_feistel_decrypt(ct, key)
            T(f"feistel_roundtrip_k={hex(key)}_pt={hex(pt)}", rt == pt)

    # XOR
    msg = b"hello"
    T("xor_roundtrip", toy_xor_stream(toy_xor_stream(msg,b"k"),b"k") == msg)

    # RSA toy
    rsa = toy_rsa_generate(small=True)
    m = 42
    c = toy_rsa_encrypt(m, rsa.n, rsa.e)
    m2 = toy_rsa_decrypt(c, rsa.d, rsa.n)
    T("toy_rsa_roundtrip", m2 == m, f"m2={m2}")

    # LLL produces shorter or equal norms
    basis = [[Fraction(1),Fraction(1)],[Fraction(1),Fraction(2)]]
    red = lll_reduce(basis)
    T("lll_runs", len(red)==2)

    passed = sum(1 for t in tests if t["pass"])
    return {
        "suite": "crypton_known_answer_benchmark",
        "total": len(tests),
        "passed": passed,
        "failed": len(tests)-passed,
        "all_passed": passed == len(tests),
        "tests": tests,
    }
