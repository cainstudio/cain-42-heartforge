"""RSI-X-inspired research-method improvement loop (scoped, honest).

We measure whether the system can improve its *search policy* for finding
high-bias differential distinguishers on ToySPN.

"Improvement" here means: higher best-bias-found per fixed evaluation budget.
This is NOT a claim of AGI or general RSI. It is a scoped meta-search experiment.
"""
from __future__ import annotations
import random, time, hashlib, json
from typing import Dict, Any, List, Tuple
from .toy_ciphers import toy_spn_encrypt

def eval_dx(dx: int, rounds: int = 4, master: int = 0x2D55) -> Dict[str, Any]:
    """Score an input difference by max output-diff probability (full enumeration)."""
    counts = {}
    for pt in range(65536):
        c1 = toy_spn_encrypt(pt, master, rounds=rounds)
        c2 = toy_spn_encrypt(pt ^ dx, master, rounds=rounds)
        dy = c1 ^ c2
        counts[dy] = counts.get(dy, 0) + 1
    top_dy = max(counts, key=counts.get)
    top_count = counts[top_dy]
    return {"dx": dx, "rounds": rounds, "top_dy": top_dy, "top_count": top_count,
            "bias_factor": top_count} # relative to uniform count 1

def random_policy(rnd: random.Random) -> int:
    return rnd.randrange(1, 65536)

def structured_policy(rnd: random.Random, memory: List[Dict[str,Any]]) -> int:
    """Adaptive policy: mutate top-performing dx values (flip/add small weight nibbles).
    Falls back to random when no memory.
    """
    if not memory or rnd.random() < 0.25:
        # sometimes explore single-nibble or two-nibble differences (structured)
        if rnd.random() < 0.5:
            nib = rnd.randrange(0,4)
            val = rnd.randrange(1,16)
            return val << (4*nib)
        return rnd.randrange(1, 65536)
    # exploit: mutate a top candidate
    top = sorted(memory, key=lambda x: x["bias_factor"], reverse=True)[:5]
    base = rnd.choice(top)["dx"]
    mutation = rnd.choice([
        lambda x: x ^ (1 << rnd.randrange(16)),
        lambda x: x ^ (rnd.randrange(1,16) << (4*rnd.randrange(4))),
        lambda x: ((x << rnd.randrange(1,4)) | (x >> (16-rnd.randrange(1,4)))) & 0xFFFF,
        lambda x: x ^ rnd.randrange(1, 65536) & 0x0F0F,
    ])
    cand = mutation(base) & 0xFFFF
    return cand if cand != 0 else 1

def run_generation(policy_name: str, budget: int, rnd: random.Random, memory: List[Dict[str,Any]], rounds: int = 4) -> Dict[str, Any]:
    evals = []
    for _ in range(budget):
        if policy_name == "random":
            dx = random_policy(rnd)
        elif policy_name == "adaptive":
            dx = structured_policy(rnd, memory)
        else:
            dx = random_policy(rnd)
        # avoid duplicates
        if any(e["dx"] == dx for e in evals):
            dx = random_policy(rnd)
        res = eval_dx(dx, rounds=rounds)
        evals.append(res)
    best = max(evals, key=lambda x: x["bias_factor"])
    mean_bias = sum(e["bias_factor"] for e in evals) / len(evals)
    return {
        "policy": policy_name,
        "budget": budget,
        "rounds": rounds,
        "best_dx": hex(best["dx"]),
        "best_bias_factor": best["bias_factor"],
        "mean_bias_factor": mean_bias,
        "evals": [{"dx": hex(e["dx"]), "bias_factor": e["bias_factor"], "top_dy": hex(e["top_dy"])} for e in evals],
    }

def run_rsix_research_loop(generations: int = 4, budget_per_gen: int = 8, rounds: int = 4, seed: int = 0) -> Dict[str, Any]:
    """Compare frozen random policy vs adaptive (memory-carrying) policy across generations.

    Both get same per-generation budget. Adaptive policy carries forward best-found candidates.
    This tests a scoped 'research method improvement' claim.
    """
    rnd = random.Random(seed)
    random_results = []
    adaptive_results = []
    memory: List[Dict[str,Any]] = []
    t0 = time.time()
    for g in range(generations):
        # random baseline (no memory)
        rr = run_generation("random", budget_per_gen, rnd, memory=[], rounds=rounds)
        rr["generation"] = g
        random_results.append(rr)
        # adaptive (uses memory from prior gens)
        ar = run_generation("adaptive", budget_per_gen, rnd, memory=memory, rounds=rounds)
        ar["generation"] = g
        adaptive_results.append(ar)
        # update memory with adaptive evals
        memory.extend(ar["evals_parsed"] if False else [{"dx": int(e["dx"],16), "bias_factor": e["bias_factor"]} for e in ar["evals"]])
        # keep memory bounded
        memory = sorted(memory, key=lambda x: x["bias_factor"], reverse=True)[:30]
    elapsed = time.time() - t0

    def summarize(rs):
        return {
            "best_bias_per_gen": [r["best_bias_factor"] for r in rs],
            "mean_bias_per_gen": [r["mean_bias_factor"] for r in rs],
            "overall_best": max(r["best_bias_factor"] for r in rs),
            "overall_mean": sum(r["mean_bias_factor"] for r in rs)/len(rs),
            "gen0_best": rs[0]["best_bias_factor"],
            "last_gen_best": rs[-1]["best_bias_factor"],
        }

    rand_sum = summarize(random_results)
    adapt_sum = summarize(adaptive_results)
    # second-order metric: did adaptive policy improve over generations relative to random?
    adapt_improvement = adapt_sum["last_gen_best"] - adapt_sum["gen0_best"]
    random_improvement = rand_sum["last_gen_best"] - rand_sum["gen0_best"]
    return {
        "suite": "rsix_research_method_improvement",
        "claim_tested": "Adaptive memory-guided differential-search policy yields better or equal best-bias discovery than frozen random under same budget (scoped toy domain).",
        "disclaimer": "Scoped toy result. NOT proof of general RSI/AGI. Single-seed demonstration; needs multi-seed replication.",
        "config": {"generations": generations, "budget_per_gen": budget_per_gen, "rounds": rounds, "seed": seed},
        "random_baseline": {"summary": rand_sum, "generations": random_results},
        "adaptive_policy": {"summary": adapt_sum, "generations": adaptive_results},
        "comparison": {
            "adaptive_overall_best": adapt_sum["overall_best"],
            "random_overall_best": rand_sum["overall_best"],
            "adaptive_minus_random_overall_best": adapt_sum["overall_best"] - rand_sum["overall_best"],
            "adaptive_gen_improvement": adapt_improvement,
            "random_gen_improvement": random_improvement,
            "adaptive_shows_improvement_over_own_gen0": adapt_improvement > 0,
            "adaptive_beats_random_overall": adapt_sum["overall_best"] >= rand_sum["overall_best"],
        },
        "elapsed_s": round(elapsed, 3),
    }
