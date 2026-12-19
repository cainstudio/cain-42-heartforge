#!/usr/bin/env python3
"""Demo: RSI-X program invention v2 (AST mutation/crossover) beyond template holes.

This demonstrates a concrete advance over the RSI-X v1 invention engine:
- v1: select one of 6 fixed templates and sample numeric holes.
- v2: AST-level mutation/crossover of program code, producing structurally
  different programs with provenance and behavior-signature novelty filtering.

We use the existing RSI-X bandit-mechanism domain as the testbed because it
matches the original RSI-X evaluator and is cheap to run.
"""
from __future__ import annotations
import json, random, hashlib, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from recursive_improvement.program_invention import (
    validate_program, ast_mutate_program, ast_crossover_programs,
    behavior_signature, invent_beyond_templates,
)

# Seed programs (same as RSI-X v1 templates, used only as initial population)
SEEDS = [
r'''
def choose_arm(n_arms, budget, pull, rng):
    pulls = [0]*n_arms; wins = [0.0]*n_arms
    for i in range(min(n_arms, max(1,2))):
        if sum(pulls) >= budget: break
        o = pull(i); pulls[i]+=1; wins[i]+=o
    while sum(pulls) < budget:
        total = sum(pulls)
        def sc(i):
            if pulls[i]==0: return 0.5
            return wins[i]/pulls[i] + 1.0 * math.sqrt(math.log(max(1,total))/pulls[i])
        i = max(range(n_arms), key=sc)
        o = pull(i); pulls[i]+=1; wins[i]+=o
    return max(range(n_arms), key=lambda i: (wins[i]/pulls[i] if pulls[i] else -1, pulls[i]))
''',
r'''
def choose_arm(n_arms, budget, pull, rng):
    pulls = [0]*n_arms; wins = [0.0]*n_arms
    t = 0
    while sum(pulls) < budget:
        t += 1
        eps = 0.5 / (1.0 + 0.1 * t)
        if rng.random() < eps:
            i = rng.randrange(n_arms)
        else:
            i = max(range(n_arms), key=lambda j: (wins[j]/pulls[j] if pulls[j] else 0.5))
        o = pull(i); pulls[i]+=1; wins[i]+=o
    return max(range(n_arms), key=lambda i: (wins[i]/pulls[i] if pulls[i] else -1, pulls[i]))
''',
r'''
def choose_arm(n_arms, budget, pull, rng):
    pulls = [0]*n_arms; wins = [0.0]*n_arms
    tau = 0.3
    while sum(pulls) < budget:
        means = [(wins[i]/pulls[i] if pulls[i] else 0.5) for i in range(n_arms)]
        mx = max(means)
        exps = [math.exp((m-mx)/max(0.01,tau)) for m in means]
        s = sum(exps); probs = [e/s for e in exps]
        r = rng.random(); acc=0.0; i=n_arms-1
        for j,p in enumerate(probs):
            acc += p
            if r <= acc: i=j; break
        o = pull(i); pulls[i]+=1; wins[i]+=o
    return max(range(n_arms), key=lambda i: (wins[i]/pulls[i] if pulls[i] else -1, pulls[i]))
''',
]

def main():
    rng = random.Random(0)
    seeds = []
    for i, code in enumerate(SEEDS):
        ok, reason = validate_program(code)
        seeds.append({"id": f"seed_{i}", "code": code, "validated": ok, "validation": reason})
        print(f"seed {i}: valid={ok} sig={behavior_signature(code)}")

    invented = invent_beyond_templates(seeds, rng, n=12, salt="demo")
    print(f"invented {len(invented)} validated novel programs")
    # show a few
    rows = []
    for c in invented:
        row = {
            "id": c["id"],
            "origin": c["origin"],
            "validated": c["validated"],
            "behavior_signature": c.get("behavior_signature"),
            "parent_id": c.get("parent_id"),
            "provenance": c.get("provenance"),
            "code_len": len(c["code"]),
        }
        rows.append(row)
        print(f" - {c['id']} origin={c['origin']} sig={c.get('behavior_signature')} parent={c.get('parent_id')}")
    # verify structural novelty: not identical to any seed
    seed_hashes = {hashlib.sha256(s["code"].encode()).hexdigest() for s in seeds}
    novel_structural = [c for c in invented if hashlib.sha256(c["code"].encode()).hexdigest() not in seed_hashes]
    novel_behavior = len({c.get("behavior_signature") for c in invented})
    out = {
        "n_seeds": len(seeds),
        "n_invented": len(invented),
        "n_structurally_distinct_from_seeds": len(novel_structural),
        "n_distinct_behavior_signatures": novel_behavior,
        "all_validated": all(c["validated"] for c in invented),
        "origins": sorted({c["origin"] for c in invented}),
        "examples": rows[:5],
        "limitation": "This demonstrates AST-level program mutation/crossover beyond fixed template hole-filling. It is not proof of open-ended invention or AGI. Novelty is measured structurally and by small probe behavior signatures; semantic novelty on real tasks requires evaluation.",
    }
    Path("reports").mkdir(exist_ok=True)
    (Path("reports")/"invention_v2_demo.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
