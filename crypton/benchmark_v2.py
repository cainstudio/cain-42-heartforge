"""CRYPTON Toy-SPN Advanced Research Benchmark V2 (authorized, synthetic only).

Target: self-defined deliberately weakened toy SPN instances (NOT real crypto).
Compares baseline vs candidate heuristics under equal compute budget.
Splits: train / validation / final_test (frozen by seed).
Metrics: success rate, guesses-to-success, false positives, runtime, 95% CI.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from crypton.toy_ciphers import toy_spn_encrypt as _encrypt, toy_spn_decrypt as _decrypt


@dataclass(frozen=True)
class Instance:
    instance_id: str
    split: str
    seed: int
    rounds: int
    key: int
    plaintext: int
    ciphertext: int


def make_instance(split: str, idx: int, seed: int, rounds: int = 2) -> Instance:
    # Deliberately weakened: 2-round toy SPN, 16-bit key/plaintext. Authorized synthetic target.
    rng = random.Random(f"{seed}|{split}|{idx}")
    key = rng.randrange(0, 1 << 16)
    pt = rng.randrange(0, 1 << 16)
    ct = _encrypt(pt, key, rounds=rounds)
    iid = hashlib.sha256(f"{split}|{idx}|{seed}|{rounds}|{key}|{pt}|{ct}".encode()).hexdigest()[:16]
    return Instance(iid, split, seed, rounds, key, pt, ct)


def make_split(seed: int, n_train: int = 8, n_val: int = 6, n_final: int = 10, rounds: int = 2) -> Dict[str, List[Instance]]:
    return {
        "train": [make_instance("train", i, seed, rounds) for i in range(n_train)],
        "validation": [make_instance("validation", i, seed, rounds) for i in range(n_val)],
        "final_test": [make_instance("final_test", i, seed, rounds) for i in range(n_final)],
    }


def score_key(inst: Instance, key: int) -> bool:
    # oracle: encrypt known plaintext and compare ciphertext (authorized toy setting)
    return _encrypt(inst.plaintext, key, rounds=inst.rounds) == inst.ciphertext


def heuristic_random_budget(inst: Instance, budget: int, rng: random.Random) -> Dict:
    # Baseline: random key guesses within budget.
    tried = set()
    guesses = 0
    for _ in range(budget):
        k = rng.randrange(0, 1 << 16)
        if k in tried:
            continue
        tried.add(k)
        guesses += 1
        if score_key(inst, k):
            return {"ok": True, "guesses": guesses, "found_key": k, "false_positive": k != inst.key}
    return {"ok": False, "guesses": guesses, "found_key": None, "false_positive": False}


def _ddt_ranked_deltas(train: List[Instance], top_n: int = 8) -> List[int]:
    # Build simple input-delta ranking from training instances by observed output-delta frequency.
    counts: Dict[Tuple[int, int], int] = {}
    for inst in train:
        for dx in range(1, 16):  # nibble-level deltas sampled over small space
            pt2 = inst.plaintext ^ (dx)
            ct2 = _encrypt(pt2, inst.key, rounds=inst.rounds)
            dy = (inst.ciphertext ^ ct2) & 0xF
            counts[(dx, dy)] = counts.get((dx, dy), 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    # return input deltas (unique)
    out = []
    for (dx, _dy), _c in ranked:
        if dx not in out:
            out.append(dx)
        if len(out) >= top_n:
            break
    return out or [1]


def heuristic_ddt_guided(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    # Candidate A: use training-derived delta ranking to prioritize key search order.
    # This is a toy heuristic (not a real differential key-recovery attack).
    tried = set()
    guesses = 0
    # prioritize keys whose low nibble relates to ranked deltas, then fill randomly
    ordered: List[int] = []
    for dx in ranked_deltas:
        for hi in range(0, 256):
            ordered.append(((hi << 8) | ((dx * 17) & 0xFF)) & 0xFFFF)
    # deterministic shuffle with rng for tie-breaking, then append randoms
    rng.shuffle(ordered)
    for k in ordered + [rng.randrange(0, 1 << 16) for _ in range(budget)]:
        if k in tried:
            continue
        tried.add(k)
        guesses += 1
        if score_key(inst, k):
            return {"ok": True, "guesses": guesses, "found_key": k, "false_positive": k != inst.key}
        if guesses >= budget:
            break
    return {"ok": False, "guesses": guesses, "found_key": None, "false_positive": False}


def heuristic_beam_ddt(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    # Candidate B: beam-style refinement - score candidate keys by consistency over delta probes.
    # Equal budget = total key score/check operations counted as guesses.
    tried = set()
    guesses = 0
    # build candidate pool (training-derived deltas)
    candidates: List[int] = []
    for dx in ranked_deltas[:8]:
        for hi in range(0, 256):
            candidates.append(((hi << 8) ^ (dx * 0x11) ^ (inst.ciphertext & 0xFF)) & 0xFFFF)
    rng.shuffle(candidates)
    # score a beam
    beam = candidates[: min(len(candidates), max(32, budget // 4))]
    scored = []
    for k in beam:
        if guesses >= budget:
            break
        ok = score_key(inst, k)
        guesses += 1
        tried.add(k)
        if ok:
            return {"ok": True, "guesses": guesses, "found_key": k, "false_positive": k != inst.key}
        # cheap secondary score: matching bits (16-bit) - higher = closer
        ct = _encrypt(inst.plaintext, k, rounds=inst.rounds)
        score = 16 - (ct ^ inst.ciphertext).bit_count()
        scored.append((score, k))
    scored.sort(reverse=True)
    for _score, k in scored:
        for delta in range(1, budget - guesses + 1):
            cand = (k ^ delta) & 0xFFFF
            if cand in tried:
                continue
            tried.add(cand)
            guesses += 1
            if score_key(inst, cand):
                return {"ok": True, "guesses": guesses, "found_key": cand, "false_positive": cand != inst.key}
            if guesses >= budget:
                return {"ok": False, "guesses": guesses, "found_key": None, "false_positive": False}
    # fill remaining budget
    while guesses < budget:
        k = rng.randrange(0, 1 << 16)
        if k in tried:
            continue
        tried.add(k)
        guesses += 1
        if score_key(inst, k):
            return {"ok": True, "guesses": guesses, "found_key": k, "false_positive": k != inst.key}
    return {"ok": False, "guesses": guesses, "found_key": None, "false_positive": False}


def _ci95(values: List[float]) -> Dict[str, float]:
    if not values:
        return {"mean": 0.0, "lo": 0.0, "hi": 0.0, "n": 0}
    n = len(values)
    mean = sum(values) / n
    if n == 1:
        return {"mean": mean, "lo": mean, "hi": mean, "n": 1}
    var = sum((x - mean) ** 2 for x in values) / (n - 1)
    se = math.sqrt(var / n)
    # t-approx for small n (95%)
    t = 2.262 if n <= 10 else 1.96
    return {"mean": mean, "lo": mean - t * se, "hi": mean + t * se, "n": n}


def run_benchmark(seed: int = 0, budget: int = 256, n_train: int = 8, n_val: int = 6, n_final: int = 10, rounds: int = 2) -> Dict:
    split = make_split(seed=seed, n_train=n_train, n_val=n_val, n_final=n_final, rounds=rounds)
    ranked_deltas = _ddt_ranked_deltas(split["train"])

    methods: Dict[str, Callable[[Instance, int, random.Random], Dict]] = {
        "baseline_random_budget": lambda inst, b, r: heuristic_random_budget(inst, b, r),
        "cand_ddt_guided": lambda inst, b, r: heuristic_ddt_guided(inst, b, r, ranked_deltas),
        "cand_beam_ddt": lambda inst, b, r: heuristic_beam_ddt(inst, b, r, ranked_deltas),
        "ablation_ddt_no_beam": lambda inst, b, r: heuristic_ddt_guided(inst, b, r, ranked_deltas[:1]),  # ablation: weaker ranking
    }

    def eval_split(split_name: str) -> Dict:
        out = {}
        for mname, fn in methods.items():
            per = []
            t0 = time.time()
            for i, inst in enumerate(split[split_name]):
                rng = random.Random(f"eval|{seed}|{split_name}|{mname}|{i}")
                res = fn(inst, budget, rng)
                per.append(res)
            elapsed = time.time() - t0
            succ = [1.0 if r["ok"] else 0.0 for r in per]
            guesses = [float(r["guesses"]) for r in per]
            fp = [1.0 if r.get("false_positive") else 0.0 for r in per]
            out[mname] = {
                "success_rate": sum(succ) / len(succ),
                "success_ci95": _ci95(succ),
                "guesses_mean": sum(guesses) / len(guesses),
                "guesses_ci95": _ci95(guesses),
                "false_positive_rate": sum(fp) / len(fp),
                "runtime_seconds": round(elapsed, 6),
                "n": len(per),
                "per_instance": per,
            }
        return out

    # IMPORTANT: final_test is evaluated but must not be used for tuning/selection.
    train_res = eval_split("train")
    val_res = eval_split("validation")
    # "selection" based only on train+val (not final_test)
    selection_score = {m: (val_res[m]["success_rate"], -val_res[m]["guesses_mean"]) for m in methods}
    selected = max(selection_score, key=lambda m: selection_score[m])
    final_res = eval_split("final_test")

    config = {"budget": budget, "rounds": rounds, "seed": seed, "n_train": n_train, "n_val": n_val, "n_final": n_final, "methods": list(methods.keys())}
    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    return {
        "experiment": "CRYPTON_TOY_SPN_BENCHMARK_V2",
        "config_hash": config_hash,
        "status": "TOY_DEMO_BENCHMARK",
        "target": "self-defined deliberately weakened 2-round 16-bit ToySPN instances (authorized synthetic only; NOT real crypto)",
        "frozen_budget_per_instance": budget,
        "rounds": rounds,
        "seed": seed,
        "splits": {"train": n_train, "validation": n_val, "final_test": n_final},
        "ranked_deltas_from_train_only": ranked_deltas,
        "selection_rule": "max validation success_rate then min guesses_mean (final_test NOT used for selection)",
        "selected_by_validation": selected,
        "results": {"train": train_res, "validation": val_res, "final_test": final_res},
        "limitations": [
            "Toy 16-bit 2-round SPN only; not a real cipher and not a real-world break.",
            "Heuristics are simple educational baselines; not state-of-the-art cryptanalysis.",
            "Single benchmark seed in this run; multi-seed aggregation needed for robustness.",
            "Budgeted key-check oracle is an authorized toy-game setup.",
            "No independent replication.",
        ],
    }


def run_multi_seed(seeds: List[int], budget: int = 2048) -> Dict:
    runs = [run_benchmark(seed=s, budget=budget) for s in seeds]
    # aggregate final_test success rates per method
    methods = list(runs[0]["results"]["final_test"].keys())
    agg = {}
    for m in methods:
        vals = [r["results"]["final_test"][m]["success_rate"] for r in runs]
        gps = [r["results"]["final_test"][m]["guesses_mean"] for r in runs]
        fps = [r["results"]["final_test"][m]["false_positive_rate"] for r in runs]
        rts = [r["results"]["final_test"][m]["runtime_seconds"] for r in runs]
        agg[m] = {
            "final_test_success_rate_mean_over_seeds": sum(vals)/len(vals),
            "per_seed_success_rate": vals,
            "success_ci95_over_seeds": _ci95(vals),
            "guesses_mean_over_seeds": sum(gps)/len(gps),
            "false_positive_rate_mean_over_seeds": sum(fps)/len(fps),
            "runtime_seconds_mean_over_seeds": sum(rts)/len(rts),
        }
    return {
        "experiment": "CRYPTON_TOY_SPN_BENCHMARK_V2_MULTI_SEED",
        "config": {"seeds": seeds, "budget": budget, "n_train": 8, "n_val": 6, "n_final": 10, "rounds": 2,
                   "methods": methods, "selection_rule": "max validation success_rate then min guesses_mean (final_test NOT used for selection)"},
        "timestamp_unix": time.time(),
        "seeds": seeds,
        "budget": budget,
        "aggregate_final_test": agg,
        "runs": runs,
    }


def main():
    out_dir = Path(__file__).resolve().parents[1] / "crypton/reports/benchmark_v2"
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    env = {
        "python": __import__("sys").version,
        "platform": __import__("platform").platform(),
        "cwd": os.getcwd(),
        "command": "python3 -m crypton.benchmark_v2",
        "timestamp_start_unix": t0,
    }
    (out_dir / "ENVIRONMENT.json").write_text(json.dumps(env, indent=2))
    (out_dir / "EXECUTION_LOG.md").write_text("# Execution Log\n\n- Status: STARTED\n- Seeds: [0,1,2]\n- Budget: 2048\n- Methods: baseline_random_budget, cand_ddt_guided, cand_beam_ddt, ablation_ddt_no_beam\n")
    report = run_multi_seed(seeds=[0, 1, 2], budget=2048)
    report["execution"] = {"status": "EXECUTED", "timestamp_end_unix": time.time(), "elapsed_seconds": round(time.time()-t0,4)}
    (out_dir / "result.json").write_text(json.dumps(report, indent=2))
    # analysis
    agg = report["aggregate_final_test"]
    lines = ["# Analysis (Toy-SPN Benchmark V2)", "", "## Aggregate (final_test, 3 seeds, budget=2048)", ""]
    for m,v in agg.items():
        lines.append(f"- {m}: mean_success={v['final_test_success_rate_mean_over_seeds']:.4f} per_seed={v['per_seed_success_rate']} ci95={v['success_ci95_over_seeds']}")
    lines += ["", "## Conclusion", "See result.json. Toy synthetic 2-round 16-bit SPN only; not real cryptographic security.", ""]
    (out_dir / "ANALYSIS.md").write_text("\n".join(lines))
    (out_dir / "LIMITATIONS.md").write_text("# Limitations\n\n- Toy 2-round 16-bit SPN only (authorized synthetic). NOT a real cipher break.\n- Small splits (train8/val6/final10) and 3 seeds; limited statistical power.\n- Heuristics are simple educational baselines.\n- No independent replication.\n- DDT guidance is weakly informative at 2 rounds; results may be inconclusive.\n")
    (out_dir / "REPRODUCE.md").write_text("# Reproduce\n\n```bash\ncd /tmp/opencode/heartforge\npython3 -m crypton.benchmark_v2\npython3 tests/test_crypton_benchmark_v2.py\npython3 -m crypton.verify --dir crypton/reports/benchmark_v2\n```\n")
    (out_dir / "EXECUTION_LOG.md").write_text(f"# Execution Log\n\n- Status: EXECUTED\n- Seeds: [0,1,2]\n- Budget: 2048 per instance\n- Methods: baseline_random_budget, cand_ddt_guided, cand_beam_ddt, ablation_ddt_no_beam\n- Started: {t0}\n- Ended: {time.time()}\n- Elapsed: {round(time.time()-t0,4)}s\n")
    # manifest (exclude self)
    manifest = {}
    for p in sorted(out_dir.rglob("*")):
        if p.is_file() and p.name != "manifest_sha256.json":
            manifest[str(p.relative_to(out_dir))] = hashlib.sha256(p.read_bytes()).hexdigest()
    (out_dir / "manifest_sha256.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"ok": True, "aggregate_final_test": report["aggregate_final_test"]}, indent=2))


if __name__ == "__main__":
    main()
