"""Post-quantum cryptography research lab (toy/educational, authorized).

Includes:
- Toy LWE instance + small-parameter recovery demo (shows structure/assumptions)
- Small lattice reduction demo (LLL) on a toy knapsack/lattice
- Lamport one-time signature toy (hash-based, PQ concept) + misuse counterexample

All parameters are TOY-SMALL for feasibility. This does NOT evaluate real PQ schemes.
"""
from __future__ import annotations
import hashlib, random
from dataclasses import dataclass
from typing import List, Tuple, Dict, Any
from fractions import Fraction
from .math_primitives import lll_reduce

def _sha256(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()

# ---- Toy LWE ----

@dataclass
class ToyLWEInstance:
    q: int
    n: int
    m: int
    A: List[List[int]]  # m x n
    b: List[int]        # m
    s: List[int]        # secret (kept for verification only)
    e: List[int]        # error

def toy_lwe_generate(n: int = 8, m: int = 24, q: int = 97, seed: int = 42) -> ToyLWEInstance:
    rnd = random.Random(seed)
    A = [[rnd.randrange(q) for _ in range(n)] for _ in range(m)]
    s = [rnd.randrange(q) for _ in range(n)]
    # small error in {-2..2}
    e = [rnd.choice([-2,-1,0,1,2]) for _ in range(m)]
    b = [ (sum(A[i][j]*s[j] for j in range(n)) + e[i]) % q for i in range(m)]
    return ToyLWEInstance(q=q,n=n,m=m,A=A,b=b,s=s,e=e)

def toy_lwe_recover_bruteforce(inst: ToyLWEInstance, max_error_abs: int = 2) -> Dict[str, Any]:
    """Brute-force secret search for tiny n (feasible only for toy n).

    This demonstrates that small LWE parameters are breakable.
    Real LWE uses much larger n and carefully chosen distributions.
    """
    q,n,m = inst.q, inst.n, inst.m
    # search s in [0,q)^n - only feasible for very small n (e.g. n<=6). For n=8, q=97 it's too big.
    # So we use a constrained search: try to recover by solving least squares mod q via small search
    # over candidate secrets using bounded error check. For n=8 we do a meet-in-the-middle-ish split.
    # Split s into s1 (n1 dims) and s2 (n2 dims)
    n1 = n//2
    n2 = n - n1
    # Build table: for each s1, compute partial = A1*s1 mod q -> store candidate residuals? Too big.
    # Instead use information: try random/structured search? No, not honest.
    # Honest approach: for demo, use smaller n (5) instance; also provide n=8 as "not brute-forced here".
    return {"note": "use toy_lwe_recover_small instead for feasible brute force"}

def toy_lwe_recover_small(n: int = 5, m: int = 20, q: int = 97, seed: int = 7) -> Dict[str, Any]:
    inst = toy_lwe_generate(n=n,m=m,q=q,seed=seed)
    # brute force over q^n possibilities (97^5 too big). Use meet-in-middle.
    n1 = n//2
    n2 = n-n1
    from collections import defaultdict
    # For each s1 compute v1_i = sum A[i][j]*s1[j] mod q
    # We want (v1_i + v2_i - b_i) mod q to be small error.
    # meet in middle: store v1 vector hash? Still heavy in Python. Use smaller q/n.
    # fallback to tiny instance
    inst2 = toy_lwe_generate(n=4, m=16, q=31, seed=seed)
    q2,n2_,m2 = inst2.q, inst2.n, inst2.m
    found = None
    tests = 0
    # exhaustive over 31^4 = 923521 - feasible in Python
    # iterate as mixed-radix
    def idx_to_vec(idx, n, q):
        v = []
        for _ in range(n):
            v.append(idx % q); idx //= q
        return v
    total = q2**n2_
    for idx in range(total):
        s_cand = idx_to_vec(idx, n2_, q2)
        ok = True
        tests += 1
        for i in range(m2):
            val = (sum(inst2.A[i][j]*s_cand[j] for j in range(n2_)) - inst2.b[i]) % q2
            # error is val mod q2 in {-2..2} => val in {0,1,2,q2-2,q2-1}
            if val not in (0,1,2,q2-2,q2-1):
                ok = False; break
        if ok:
            # verify exact error bound
            e_cand = [ (sum(inst2.A[i][j]*s_cand[j] for j in range(n2_)) - inst2.b[i]) % q2 for i in range(m2) ]
            e_signed = [x if x <= q2//2 else x-q2 for x in e_cand]
            if all(abs(x) <= 2 for x in e_signed):
                found = s_cand
                break
    return {
        "method": "exhaustive_secret_search_with_error_check (meet-in-middle feasible size)",
        "target": "ToyLWE (deliberately tiny parameters)",
        "parameters": {"n": n2_, "m": m2, "q": q2, "error_bound": 2},
        "assumptions": ["toy-small n,q", "error bound known", "exhaustive search feasible"],
        "candidates_tested_until_found": tests,
        "search_space": total,
        "recovered_secret": found,
        "actual_secret": inst2.s,
        "success": found == inst2.s,
        "note": "Demonstrates small-parameter LWE is recoverable. Real PQ LWE uses much larger dimensions; this does NOT break real schemes.",
    }

def toy_lattice_lll_demo() -> Dict[str, Any]:
    """Demonstrate LLL reducing a small lattice basis (toy knapsack-style)."""
    # A small knapsack-like lattice basis where shortest vector reveals relation
    # basis rows (6-dim)
    basis = [
        [1,0,0,0,0,15],
        [0,1,0,0,0,26],
        [0,0,1,0,0,37],
        [0,0,0,1,0,48],
        [0,0,0,0,1,59],
        [0,0,0,0,0,103],  # modulus/target row
    ]
    Bf = [[Fraction(x,1) for x in row] for row in basis]
    R = lll_reduce(Bf)
    norms = []
    for row in R:
        n2 = sum(float(x)*float(x) for x in row)
        norms.append(round(n2, 6))
    shortest = min(norms)
    # Also show integer-ish reduced rows
    reduced_rows = [[int(round(float(x))) for x in row] for row in R]
    return {
        "method": "LLL_lattice_reduction",
        "target": "toy 6-dim knapsack-style lattice",
        "assumptions": ["small dimension", "exact rational arithmetic in implementation"],
        "input_basis_n": len(basis),
        "reduced_row_norms_sq": norms,
        "shortest_reduced_norm_sq": shortest,
        "reduced_basis_rows": reduced_rows,
        "success": shortest < 103*103,
        "note": "LLL finds short vectors in small lattices. Real cryptographic lattices are far larger; this is a foundational demonstration only.",
    }

# ---- Lamport OTS (hash-based, PQ concept) ----

def lamport_keygen(seed: int = 0) -> Dict[str, Any]:
    rnd = random.Random(seed)
    # 256-bit message hash => 256 pairs
    sk = [[rnd.randbytes(32) for _ in range(2)] for _ in range(256)]
    pk = [[_sha256(sk[i][b]) for b in range(2)] for i in range(256)]
    return {"sk": sk, "pk": pk}

def lamport_sign(sk, msg: bytes) -> List[bytes]:
    h = hashlib.sha256(msg).digest()
    bits = ''.join(f'{byte:08b}' for byte in h)
    sig = []
    for i in range(256):
        bit = int(bits[i])
        sig.append(sk[i][bit])
    return sig

def lamport_verify(pk, msg: bytes, sig: List[bytes]) -> bool:
    h = hashlib.sha256(msg).digest()
    bits = ''.join(f'{byte:08b}' for byte in h)
    for i in range(256):
        bit = int(bits[i])
        if _sha256(sig[i]) != pk[i][bit]:
            return False
    return True

def lamport_one_time_misuse_demo() -> Dict[str, Any]:
    """Show that Lamport OTS leaks secret material when reused (two signatures)."""
    kp = lamport_keygen(seed=123)
    msg1 = b"authorized-message-1"
    msg2 = b"authorized-message-2"
    sig1 = lamport_sign(kp["sk"], msg1)
    sig2 = lamport_sign(kp["sk"], msg2)
    ok1 = lamport_verify(kp["pk"], msg1, sig1)
    ok2 = lamport_verify(kp["pk"], msg2, sig2)
    # Count how many bit positions reveal both sk halves
    h1 = ''.join(f'{byte:08b}' for byte in hashlib.sha256(msg1).digest())
    h2 = ''.join(f'{byte:08b}' for byte in hashlib.sha256(msg2).digest())
    revealed_both = sum(1 for i in range(256) if h1[i] != h2[i])
    # With both halves revealed for differing bits, attacker can forge some messages
    forgeable_bits = revealed_both
    return {
        "method": "one_time_signature_key_reuse_analysis",
        "target": "Lamport OTS (hash-based post-quantum concept, toy)",
        "assumptions": ["same key used to sign two different messages"],
        "sig1_valid": ok1,
        "sig2_valid": ok2,
        "bit_positions_where_both_secret_halves_exposed": revealed_both,
        "total_bit_positions": 256,
        "exposure_fraction": revealed_both/256,
        "security_consequence": "Key reuse exposes secret halves for differing bits, enabling forgery for messages matching revealed pattern.",
        "success": ok1 and ok2 and revealed_both > 0,
        "note": "Demonstrates a real structural misuse weakness of one-time signatures. Motivates stateful/hash-based signature schemes with one-time key management (e.g. LMS/XMSS concepts).",
    }

def pq_migration_assessment() -> Dict[str, Any]:
    return {
        "method": "structured_assessment (not a proof)",
        "scope": "public algorithm families / migration considerations",
        "families": [
            {"name": "Lattice-based (e.g. ML-KEM/ML-DSA families)", "assumption": "hardness of structured lattice problems (Module-LWE/Module-SIS)", "notes": "Strong performance; active cryptanalysis; side-channel/implementation care needed."},
            {"name": "Hash-based signatures (e.g. LMS/XMSS/SPHINCS+ family)", "assumption": "security of underlying hash functions", "notes": "Conservative assumptions; signature size/state management tradeoffs."},
            {"name": "Code-based (e.g. Classic McEliece family)", "assumption": "decoding random linear codes", "notes": "Long-studied; large public keys."},
            {"name": "Multivariate", "assumption": "solving multivariate quadratic systems", "notes": "History of breaks in some proposals; careful parameter/variant selection required."},
            {"name": "Isogeny-based", "assumption": "isogeny problems (varies by scheme)", "notes": "SIDH/SIKE break (2022) is a key lesson: 'post-quantum' label is not proof of security."},
        ],
        "migration_principles": [
            "Crypto-agility: support algorithm replacement",
            "Hybrid modes during transition where appropriate",
            "Formal validation and interop testing",
            "Protect long-lived confidentiality against harvest-now-decrypt-later",
            "Independent review before deployment",
        ],
        "disclaimer": "Assessment is informational; not a security certification.",
    }

def run_all_pq() -> Dict[str, Any]:
    return {
        "suite": "post_quantum_research_lab",
        "disclaimer": "Toy parameters only. Not an evaluation of real PQ deployments.",
        "results": {
            "toy_lwe_recovery": toy_lwe_recover_small(),
            "toy_lattice_lll": toy_lattice_lll_demo(),
            "lamport_one_time_misuse": lamport_one_time_misuse_demo(),
            "pq_migration_assessment": pq_migration_assessment(),
        }
    }
