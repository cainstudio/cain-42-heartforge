#!/usr/bin/env python3
"""Run all Crypton Genesis experiments and produce evidence artifacts."""
from __future__ import annotations
import json, os, sys, time, platform, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from crypton.benchmark import run_benchmarks
from crypton.cryptanalysis import run_all_cryptanalysis
from crypton.pq_lab import run_all_pq
from crypton.hypothesis_engine import run_hypothesis_batch
from crypton.rsix_research import run_rsix_research_loop
from crypton.verify import build_manifest, verify_manifest

def sha256_obj(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()

def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

def main():
    t0 = time.time()
    reports = ROOT / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    env = {
        "python": sys.version,
        "platform": platform.platform(),
        "cwd": str(ROOT),
        "timestamp_unix": int(time.time()),
    }
    write_json(reports / "env.json", env)

    print("[1/5] benchmarks...")
    bench = run_benchmarks()
    write_json(reports / "benchmark.json", bench)
    print(f"  benchmarks: {bench['passed']}/{bench['total']} passed")

    print("[2/5] toy cryptanalysis...")
    crypt = run_all_cryptanalysis()
    write_json(reports / "cryptanalysis.json", crypt)
    # quick summary
    xor_ok = crypt["results"]["xor_frequency_recovery"]["key_recovered_correctly"]
    brute = crypt["results"]["spn_bruteforce_key_recovery"]
    rsa = crypt["results"]["toy_rsa_factorization"]
    print(f"  xor key recovered={xor_ok} spn brute unique={brute['unique_solution']} rsa factored={rsa['success']}")

    print("[3/5] post-quantum lab...")
    pq = run_all_pq()
    write_json(reports / "pq_lab.json", pq)
    lwe = pq["results"]["toy_lwe_recovery"]
    lam = pq["results"]["lamport_one_time_misuse"]
    print(f"  toy_lwe recovered={lwe['success']} lamport_misuse_demo={lam['success']}")

    print("[4/5] hypothesis engine...")
    hyp = run_hypothesis_batch(n=10, seed=0)
    write_json(reports / "hypotheses.json", hyp)
    print(f"  hypotheses supported={hyp['supported']}/{hyp['n_hypotheses']}")

    print("[5/5] RSI-X research-method loop...")
    rsix = run_rsix_research_loop(generations=4, budget_per_gen=8, rounds=4, seed=0)
    write_json(reports / "rsix_research_loop.json", rsix)
    comp = rsix["comparison"]
    print(f"  adaptive_best={comp['adaptive_overall_best']} random_best={comp['random_overall_best']} adaptive_beats_random={comp['adaptive_beats_random_overall']}")

    elapsed = round(time.time() - t0, 3)

    summary = {
        "project": "CAIN-42 CRYPTON GENESIS",
        "status_labels": {"AGI": "NOT_ESTABLISHED", "RSI": "EXPERIMENTAL", "FULL_RSI": "NOT_ESTABLISHED"},
        "elapsed_s": elapsed,
        "benchmarks": {"passed": bench["passed"], "total": bench["total"], "all_passed": bench["all_passed"]},
        "cryptanalysis": {
            "xor_key_recovered_correctly": xor_ok,
            "spn_actual_key_found": brute["actual_key_found"],
            "spn_unique_solution": brute["unique_solution"],
            "spn_distinguisher_signal": crypt["results"]["spn_differential_distinguisher"]["distinguisher_signal"],
            "toy_rsa_factored": rsa["success"],
            "ddt_max_nontrivial": crypt["results"]["spn_ddt"]["max_nontrivial_ddt_entry"],
            "lat_max_bias_abs": crypt["results"]["spn_lat"]["max_nontrivial_bias_abs"],
        },
        "post_quantum": {
            "toy_lwe_secret_recovered": lwe["success"],
            "lll_demo_success": pq["results"]["toy_lattice_lll"]["success"],
            "lamport_misuse_demo": lam["success"],
        },
        "hypotheses": {"n": hyp["n_hypotheses"], "supported": hyp["supported"], "refuted": hyp["refuted"]},
        "rsix_research_loop": comp,
        "artifacts": {
            "benchmark": "reports/benchmark.json",
            "cryptanalysis": "reports/cryptanalysis.json",
            "pq_lab": "reports/pq_lab.json",
            "hypotheses": "reports/hypotheses.json",
            "rsix_research_loop": "reports/rsix_research_loop.json",
        }
    }
    write_json(reports / "summary.json", summary)

    # manifest (exclude manifests dir itself to avoid circularity; add after)
    manifest = build_manifest(ROOT, include_dirs=["crypton","experiments","reports","proofs","data","tests"])
    write_json(ROOT / "manifests" / "evidence_manifest_sha256.json", manifest)
    # verify
    v = verify_manifest(manifest, ROOT)
    write_json(reports / "manifest_verification.json", v)

    print(f"\nDONE in {elapsed}s")
    print(f"Manifest verified: {v['ok']} ({v['checked']} files)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
