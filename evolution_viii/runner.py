"""Deterministic governed experiment runner for toy SPN (synthetic only).

NO AUTHORIZATION -> NO EXECUTION.
This is NOT a real-world cryptographic attack.
"""
from __future__ import annotations
import argparse, json, os, platform, random, sys, time
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cain42.governance import load_authorization, require_authorization, write_decision
from evolution_viii.manifest import build_manifest, write_json, sha256_file
from crypton.benchmark_v2 import (
    make_split, score_key, _ddt_ranked_deltas, _encrypt,
    heuristic_random_budget, heuristic_ddt_guided, heuristic_beam_ddt,
)


def control_exhaustive_verify(inst, budget: int, ranked_deltas: List[int]) -> Dict[str, Any]:
    """Deterministic full-space control for 16-bit toy key. NOT scalable."""
    tried = 0
    # deterministic order: try delta-derived candidates first, then linear scan
    seen = set()
    order = []
    for dx in ranked_deltas[:16]:
        base = (dx * 0x1111) & 0xFFFF
        for hi in range(256):
            order.append((base ^ (hi << 8)) & 0xFFFF)
    # fill remaining
    for k in range(65536):
        order.append(k)
    for k in order:
        if k in seen:
            continue
        seen.add(k)
        if tried >= budget:
            break
        tried += 1
        if score_key(inst, k):
            return {"ok": True, "guesses": tried, "found_key": k, "false_positive": k != inst.key}
    return {"ok": False, "guesses": tried, "found_key": None, "false_positive": False}


def cand_beam_ddt_deterministic(inst, budget: int, ranked_deltas: List[int]) -> Dict[str, Any]:
    """Beam DDT without RNG shuffle - deterministic/reproducible given same inputs."""
    tried = set()
    beam = []
    for dx in ranked_deltas[:8]:
        for lo in range(0, 256, 1):
            k = ((dx * 0x11) ^ (lo << 8) ^ inst.ciphertext) & 0xFFFF
            beam.append(k)
    # no shuffle: deterministic order
    beam = beam[:max(1, budget // 4)]
    guesses = 0
    scored = []
    for k in beam:
        if k in tried or guesses >= budget:
            continue
        tried.add(k); guesses += 1
        ok = score_key(inst, k)
        if ok:
            return {"ok": True, "guesses": guesses, "found_key": k, "false_positive": k != inst.key}
        ct = _encrypt(inst.plaintext, k, rounds=inst.rounds)
        score = 16 - bin(ct ^ inst.ciphertext).count("1")
        scored.append((score, k))
    scored.sort(reverse=True)
    for score, k in scored:
        for delta in range(1, min(256, budget - guesses + 1)):
            cand = (k ^ delta) & 0xFFFF
            if cand in tried:
                continue
            tried.add(cand); guesses += 1
            ok = score_key(inst, cand)
            if ok:
                return {"ok": True, "guesses": guesses, "found_key": cand, "false_positive": cand != inst.key}
            if guesses >= budget:
                break
        if guesses >= budget:
            break
    # deterministic linear fallback
    for k in range(65536):
        if guesses >= budget or len(tried) >= 65536:
            break
        if k in tried:
            continue
        tried.add(k); guesses += 1
        if score_key(inst, k):
            return {"ok": True, "guesses": guesses, "found_key": k, "false_positive": k != inst.key}
    return {"ok": False, "guesses": guesses, "found_key": None, "false_positive": False}


def run(seed=20261220, budget=2048, n_train=8, n_val=6, n_final=20, rounds=2):
    split = make_split(seed=seed, n_train=n_train, n_val=n_val, n_final=n_final, rounds=rounds)
    ranked_deltas = _ddt_ranked_deltas(split["train"])

    def m_random(inst, b, r): return heuristic_random_budget(inst, b, r)
    def m_ddt(inst, b, r): return heuristic_ddt_guided(inst, b, r, ranked_deltas)
    def m_beam(inst, b, r): return heuristic_beam_ddt(inst, b, r, ranked_deltas)
    def m_beam_det(inst, b, r): return cand_beam_ddt_deterministic(inst, b, ranked_deltas)
    def m_exhaustive(inst, b, r): return control_exhaustive_verify(inst, b, ranked_deltas)

    methods = {
        "baseline_random_budget": m_random,
        "baseline_ddt_guided": m_ddt,
        "reference_beam_ddt_rng": m_beam,
        "candidate_beam_ddt_deterministic": m_beam_det,
        "control_exhaustive_16bit_upper_bound": m_exhaustive,
    }

    raw_records = []
    summary = {}
    for split_name in ["train", "validation", "final_test"]:
        summary[split_name] = {}
        for mname, fn in methods.items():
            per = []
            t0 = time.time()
            for i, inst in enumerate(split[split_name]):
                rng = random.Random(f"viii|{seed}|{split_name}|{mname}|{i}")
                res = fn(inst, budget, rng)
                rec = {
                    "run": "evolution_viii",
                    "seed": seed,
                    "split": split_name,
                    "method": mname,
                    "instance_index": i,
                    "plaintext": inst.plaintext,
                    "ciphertext": inst.ciphertext,
                    "true_key": inst.key,
                    "rounds": inst.rounds,
                    "budget": budget,
                    "ok": bool(res["ok"]),
                    "guesses": int(res["guesses"]),
                    "found_key": res["found_key"],
                    "false_positive": bool(res.get("false_positive", False)),
                    "true_key_recovered": bool(res["ok"] and res.get("found_key") == inst.key),
                }
                per.append(rec)
                raw_records.append(rec)
            elapsed = time.time() - t0
            n = len(per)
            succ = sum(1 for r in per if r["ok"]) / n
            true_key = sum(1 for r in per if r["true_key_recovered"]) / n
            fp = sum(1 for r in per if r["false_positive"]) / n
            guesses = sum(r["guesses"] for r in per) / n
            summary[split_name][mname] = {
                "n": n,
                "oracle_success_rate": succ,
                "true_key_success_rate": true_key,
                "false_positive_rate": fp,
                "guesses_mean": guesses,
                "runtime_seconds": round(elapsed, 6),
            }
    return {
        "experiment": "CRYPTON_EVOLUTION_VIII_TOY_SPN_FRAMEWORK",
        "note": "Authorized synthetic toy SPN only. Not real-world cryptography. control_exhaustive_16bit_upper_bound is a 16-bit upper-bound control, not a scalable method.",
        "config": {"seed": seed, "budget": budget, "n_train": n_train, "n_val": n_val, "n_final": n_final, "rounds": rounds, "methods": list(methods.keys())},
        "summary": summary,
        "raw_records": raw_records,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--auth", required=True, help="Path to authorization JSON (required)")
    ap.add_argument("--out", default="reports/evolution_viii")
    ap.add_argument("--seed", type=int, default=20261220)
    ap.add_argument("--budget", type=int, default=2048)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    auth = load_authorization(args.auth)
    decision = require_authorization(auth, scope="crypton.toy_spn.benchmark", target="toy_spn_16bit", requested_budget=args.budget)
    write_decision(out / "authorization_decision.json", decision)

    t0 = time.time()
    env = {
        "python": sys.version,
        "platform": platform.platform(),
        "cwd": os.getcwd(),
        "command": " ".join(sys.argv),
        "timestamp_start_unix": t0,
    }
    write_json(out / "ENVIRONMENT.json", env)

    report = run(seed=args.seed, budget=args.budget)
    report["execution"] = {
        "status": "EXECUTED",
        "elapsed_seconds": round(time.time() - t0, 6),
        "timestamp_end_unix": time.time(),
        "authorization_digest": decision["auth_digest"],
    }
    # write raw and summary separately for independent verification
    write_json(out / "raw_records.json", {"records": report["raw_records"]})
    summary_only = {k: v for k, v in report.items() if k != "raw_records"}
    write_json(out / "summary.json", summary_only)

    # manifest
    manifest = build_manifest(out)
    write_json(out / "manifest_sha256.json", manifest)
    print(json.dumps({"ok": True, "decision": "ALLOW", "out": str(out), "final_test": summary_only["summary"]["final_test"]}, indent=2))


if __name__ == "__main__":
    main()
