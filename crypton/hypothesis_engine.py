"""Hypothesis generation and evaluation for authorized toy-cryptanalysis research.

A hypothesis is a concrete, testable claim about a toy target. The engine:
- generates hypotheses (parameterized)
- runs experiments
- records outcome, evidence, and limitations
"""
from __future__ import annotations
import random, time, hashlib, json
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Callable
from .toy_ciphers import toy_spn_encrypt
from .math_primitives import chi_square

@dataclass
class Hypothesis:
    id: str
    statement: str
    target: str
    assumptions: List[str]
    method: str
    parameters: Dict[str, Any]
    status: str = "pending"  # pending/supported/refuted/inconclusive
    evidence: Dict[str, Any] = None
    limitations: List[str] = None

def _hid(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()[:12]

def generate_spn_differential_hypotheses(n: int = 12, seed: int = 0) -> List[Hypothesis]:
    rnd = random.Random(seed)
    hyps = []
    # generate hypotheses about which input difference gives strongest distinguisher
    for _ in range(n):
        dx = rnd.randrange(1, 65536)
        rounds = rnd.choice([2,3,4])
        stmt = f"For ToySPN rounds={rounds}, input difference dx={hex(dx)} produces a non-uniform output-difference distribution (max prob > 2/65536)."
        hyps.append(Hypothesis(
            id=_hid(stmt),
            statement=stmt,
            target=f"ToySPN rounds={rounds}",
            assumptions=["toy cipher", "full plaintext enumeration", "chosen input difference"],
            method="differential_distinguisher_enumeration",
            parameters={"dx": dx, "rounds": rounds},
            limitations=["toy 16-bit block; result does not transfer to real ciphers"],
        ))
    return hyps

def evaluate_spn_differential_hypothesis(h: Hypothesis) -> Hypothesis:
    dx = int(h.parameters["dx"])
    rounds = int(h.parameters["rounds"])
    counts = {}
    # sample-based for speed when rounds fixed; but 65536 is cheap
    for pt in range(65536):
        c1 = toy_spn_encrypt(pt, 0x2D55, rounds=rounds)
        c2 = toy_spn_encrypt(pt ^ dx, 0x2D55, rounds=rounds)
        dy = c1 ^ c2
        counts[dy] = counts.get(dy, 0) + 1
    top_dy = max(counts, key=counts.get)
    top_count = counts[top_dy]
    prob = top_count / 65536
    # chi-square against uniform
    expected = [1.0] * 65536  # expected count per bin = 1
    # compute chi-square over observed (sparse)
    # chi2 = sum((c-1)^2/1) over observed + sum((0-1)^2/1) over missing
    chi2 = sum((c-1)*(c-1) for c in counts.values()) + (65536 - len(counts))
    h.evidence = {
        "dx": hex(dx),
        "rounds": rounds,
        "top_dy": hex(top_dy),
        "top_count": top_count,
        "max_prob": prob,
        "uniform_prob": 1/65536,
        "bias_factor": prob / (1/65536),
        "chi_square": chi2,
        "distinct_output_diffs": len(counts),
    }
    # supported if clearly non-uniform
    if prob > 2/65536:
        h.status = "supported"
    else:
        h.status = "refuted"
    h.limitations = h.limitations or []
    return h

def run_hypothesis_batch(n: int = 12, seed: int = 0) -> Dict[str, Any]:
    hyps = generate_spn_differential_hypotheses(n=n, seed=seed)
    results = []
    t0 = time.time()
    for h in hyps:
        results.append(asdict(evaluate_spn_differential_hypothesis(h)))
    elapsed = time.time() - t0
    supported = sum(1 for r in results if r["status"] == "supported")
    return {
        "suite": "hypothesis_engine_spn_differential",
        "n_hypotheses": n,
        "supported": supported,
        "refuted": n - supported,
        "elapsed_s": round(elapsed, 3),
        "results": results,
    }
