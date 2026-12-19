#!/usr/bin/env python3
"""CRYPTON Toy-SPN/Feistel Advanced Research Benchmark V2.

Authorized self-defined toy ciphers only. NOT real cryptanalysis.
Frozen split: dev / validation / final_test. Final test is not used for tuning.
Equal compute budget (key evaluations). Multiple seeds. Negative control.
"""
from __future__ import annotations
import json, hashlib, time, random, math, sys
from pathlib import Path
from typing import Dict, Any, List, Tuple, Callable

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from crypton.cryptanalysis.toy_ciphers.toy_spn import encrypt_block as spn_enc
from crypton.cryptanalysis.toy_ciphers.toy_feistel import encrypt_block as fei_enc

EncryptFn = Callable[[int,int,int], int]

def get_cipher(name: str) -> EncryptFn:
    return spn_enc if name == 'toy_spn' else fei_enc

def score_key(enc: EncryptFn, rounds: int, key: int, pairs: List[Dict[str,int]]) -> Tuple[int,int]:
    exact = 0
    nib = 0
    for p in pairs:
        ct = enc(p['pt'], key, rounds)
        target = p['ct']
        if ct == target:
            exact += 1
        x = ct ^ target
        for i in range(4):
            if ((x >> (i*4)) & 0xF) == 0:
                nib += 1
    return (exact, nib)

def random_search(enc: EncryptFn, case: Dict[str,Any], budget: int, rng: random.Random) -> Dict[str,Any]:
    best = (-1,-1)
    found = None
    evals = 0
    for _ in range(budget):
        k = rng.randrange(0, 2**case['key_bits'])
        evals += 1
        s = score_key(enc, case['rounds'], k, case['pairs'])
        if s > best:
            best = s
        if s[0] == len(case['pairs']):
            found = k
            break
    return {"found":found is not None,"evals":evals,"best_exact":best[0],"best_nibble":best[1]}

def constraint_guided_search(enc: EncryptFn, case: Dict[str,Any], budget: int, rng: random.Random) -> Dict[str,Any]:
    """Heuristic constraint-guided local/beam search (no SAT/SMT installed)."""
    best_k = rng.randrange(0, 2**case['key_bits'])
    best_s = score_key(enc, case['rounds'], best_k, case['pairs'])
    evals = 1
    if best_s[0] == len(case['pairs']):
        return {"found":True,"evals":evals,"best_exact":best_s[0],"best_nibble":best_s[1]}
    beam=[(best_s,best_k)]
    seen={best_k}
    while evals < budget:
        beam.sort(reverse=True)
        base_s,base_k = beam[0]
        for nflip in (1,1,2,4,8):
            if evals >= budget: break
            k = base_k
            for _ in range(nflip):
                k ^= 1 << rng.randrange(case['key_bits'])
            k &= (2**case['key_bits'])-1
            if k in seen: continue
            seen.add(k)
            s = score_key(enc, case['rounds'], k, case['pairs']); evals += 1
            if s > best_s: best_s,best_k = s,k
            beam.append((s,k))
            if len(beam) > 32:
                beam.sort(reverse=True); beam=beam[:16]
            if s[0] == len(case['pairs']):
                return {"found":True,"evals":evals,"best_exact":s[0],"best_nibble":s[1]}
        if evals < budget:
            k = rng.randrange(0, 2**case['key_bits'])
            if k not in seen:
                seen.add(k)
                s = score_key(enc, case['rounds'], k, case['pairs']); evals += 1
                if s > best_s: best_s,best_k = s,k
                beam.append((s,k))
                if s[0] == len(case['pairs']):
                    return {"found":True,"evals":evals,"best_exact":s[0],"best_nibble":s[1]}
    return {"found":False,"evals":evals,"best_exact":best_s[0],"best_nibble":best_s[1]}

def constraint_guided_v2(enc: EncryptFn, case: Dict[str,Any], budget: int, rng: random.Random) -> Dict[str,Any]:
    """Candidate v2: beam search + periodic nibble-structured restart.
    Improvement hypothesis: structured restarts reduce local traps vs v1.
    (This is a heuristic candidate; not SAT/SMT.)"""
    best_k = rng.randrange(0, 2**case['key_bits'])
    best_s = score_key(enc, case['rounds'], best_k, case['pairs'])
    evals = 1
    if best_s[0] == len(case['pairs']):
        return {"found":True,"evals":evals,"best_exact":best_s[0],"best_nibble":best_s[1]}
    beam=[(best_s,best_k)]
    seen={best_k}
    restarts = 0
    while evals < budget:
        beam.sort(reverse=True)
        base_s,base_k = beam[0]
        for nflip in (1,1,2,3,4):
            if evals >= budget: break
            k = base_k
            for _ in range(nflip):
                k ^= 1 << rng.randrange(case['key_bits'])
            k &= (2**case['key_bits'])-1
            if k in seen: continue
            seen.add(k)
            s = score_key(enc, case['rounds'], k, case['pairs']); evals += 1
            if s > best_s: best_s,best_k = s,k
            beam.append((s,k))
            if len(beam) > 40:
                beam.sort(reverse=True); beam=beam[:20]
            if s[0] == len(case['pairs']):
                return {"found":True,"evals":evals,"best_exact":s[0],"best_nibble":s[1]}
        # structured restart: keep best nibble pattern, randomize others
        if evals < budget and evals % 128 == 0:
            restarts += 1
            mask = rng.randrange(0, 0x10000)
            k = (best_k & mask) | (rng.randrange(0,0x10000) & (~mask & 0xFFFF))
            k &= (2**case['key_bits'])-1
            if k not in seen:
                seen.add(k)
                s = score_key(enc, case['rounds'], k, case['pairs']); evals += 1
                beam.append((s,k))
                if s > best_s: best_s,best_k = s,k
                if s[0] == len(case['pairs']):
                    return {"found":True,"evals":evals,"best_exact":s[0],"best_nibble":s[1]}
        if evals < budget:
            k = rng.randrange(0, 2**case['key_bits'])
            if k not in seen:
                seen.add(k); s = score_key(enc, case['rounds'], k, case['pairs']); evals += 1
                beam.append((s,k))
                if s > best_s: best_s,best_k = s,k
                if s[0] == len(case['pairs']):
                    return {"found":True,"evals":evals,"best_exact":s[0],"best_nibble":s[1]}
    return {"found":False,"evals":evals,"best_exact":best_s[0],"best_nibble":best_s[1],"restarts":restarts}

def negative_control_random_oracle(enc: EncryptFn, case: Dict[str,Any], budget: int, rng: random.Random) -> Dict[str,Any]:
    fake = dict(case)
    fake['pairs'] = [{"pt": p['pt'], "ct": rng.randrange(0,0x10000)} for p in case['pairs']]
    res = constraint_guided_search(enc, fake, budget, rng)
    res['note'] = 'negative control (random-oracle targets)'
    return res


def make_case(rng: random.Random, cid: str, cipher: str, rounds: int) -> Dict[str,Any]:
    key = rng.randrange(0, 0x10000)
    pairs = []
    for _ in range(2):
        pairs.append({"pt": rng.randrange(0,0x10000)})
    return {"case_id": cid, "cipher": cipher, "rounds": rounds, "key": key, "pairs": pairs, "key_bits": 16}

def make_benchmark():
    rng = random.Random(20261219)
    dev, val, test = [], [], []
    # frozen split: dev/val/test (final_test untouched for tuning)
    for i in range(5):
        dev.append(make_case(rng, f"dev_spn_{i}", "toy_spn", 4))
        dev.append(make_case(rng, f"dev_fei_{i}", "toy_feistel", 4))
    for i in range(5):
        val.append(make_case(rng, f"val_spn_{i}", "toy_spn", 4))
        val.append(make_case(rng, f"val_fei_{i}", "toy_feistel", 4))
    for i in range(5):
        test.append(make_case(rng, f"test_spn_{i}", "toy_spn", 4))
        test.append(make_case(rng, f"test_fei_{i}", "toy_feistel", 4))
    return {"benchmark":"crypton_toy_benchmark_v2","seed":20261219,"dev":dev,"validation":val,"final_test":test}

def materialize(cases):
    for case in cases:
        enc = get_cipher(case['cipher'])
        for p in case['pairs']:
            p['ct'] = enc(p['pt'], case['key'], case['rounds'])
    return cases

def wilson(successes:int, n:int, z:float=1.96):
    if n==0: return (0.0,0.0)
    phat = successes/n
    denom = 1 + z*z/n
    center = (phat + z*z/(2*n))/denom
    half = z*math.sqrt((phat*(1-phat)+z*z/(4*n))/n)/denom
    return (max(0.0, center-half), min(1.0, center+half))

def run_split(cases, methods, budget, seeds):
    out = {}
    for mname, mfn in methods.items():
        per_seed = []
        all_found = []
        for s in seeds:
            rng = random.Random(s)
            found = 0
            rows = []
            for case in cases:
                enc = get_cipher(case['cipher'])
                case_rng = random.Random(rng.randrange(10**9))
                r = mfn(enc, case, budget, case_rng)
                r['correct'] = bool(r.get('found'))
                rows.append({"case_id":case['case_id'],"found":r['found'],"evals":r['evals']})
                if r['found']: found += 1
            rate = found/len(cases)
            per_seed.append({"seed":s,"found":found,"n":len(cases),"success_rate":rate,"mean_evals":sum(x['evals'] for x in rows)/len(rows)})
            all_found.append(rate)
        mean = sum(all_found)/len(all_found)
        # simple normal approx CI over seeds (small n) + Wilson over pooled
        pooled_n = len(cases)*len(seeds)
        pooled_s = sum(int(round(r*len(cases))) for r in all_found)
        # better: pooled from per_seed
        pooled_s = sum(ps['found'] for ps in per_seed)
        wlo, whi = wilson(pooled_s, pooled_n)
        if len(all_found) > 1:
            var = sum((x-mean)**2 for x in all_found)/(len(all_found)-1)
            se = math.sqrt(var/len(all_found))
        else:
            se = 0.0
        out[mname] = {
            "per_seed": per_seed,
            "mean_success_rate": mean,
            "seed_se": se,
            "seed_ci95_normal": [max(0.0, mean-1.96*se), min(1.0, mean+1.96*se)],
            "pooled_found": pooled_s,
            "pooled_n": pooled_n,
            "pooled_success_rate": pooled_s/pooled_n,
            "pooled_wilson_95": [wlo, whi],
        }
    return out

def main():
    t0 = time.time()
    bench = make_benchmark()
    # materialize all splits
    for split in ('dev','validation','final_test'):
        materialize(bench[split])
    budget = 1024
    seeds = [11, 22, 33, 44, 55]  # multiple fixed seeds
    methods = {
        "random_search_baseline": random_search,
        "constraint_guided_v1": constraint_guided_search,
        "constraint_guided_v2_candidate": constraint_guided_v2,
        "negative_control_random_oracle": negative_control_random_oracle,
    }
    # IMPORTANT: final_test is evaluated but was not used for tuning (dev only; no tuning loop here)
    splits = {}
    for split in ('dev','validation','final_test'):
        splits[split] = run_split(bench[split], methods, budget, seeds)

    # decision based on dev+validation only; final_test reported separately
    dev_v1 = splits['dev']['constraint_guided_v1']['mean_success_rate']
    dev_v2 = splits['dev']['constraint_guided_v2_candidate']['mean_success_rate']
    val_v2 = splits['validation']['constraint_guided_v2_candidate']['mean_success_rate']
    val_base = splits['validation']['random_search_baseline']['mean_success_rate']
    test_v2 = splits['final_test']['constraint_guided_v2_candidate']['mean_success_rate']
    test_base = splits['final_test']['random_search_baseline']['mean_success_rate']
    test_v1 = splits['final_test']['constraint_guided_v1']['mean_success_rate']

    report = {
        "experiment":"crypton_toy_advanced_benchmark_v2",
        "timestamp_unix": time.time(),
        "elapsed_seconds": round(time.time()-t0,4),
        "target":"self-defined toy SPN/Feistel (4 rounds, 16-bit keys) - authorized educational only",
        "budget_evals_per_case": budget,
        "seeds": seeds,
        "n_cases_per_split": {k:len(bench[k]) for k in ('dev','validation','final_test')},
        "splits": splits,
        "selection_rule": "Candidate chosen/tuned on dev only; validation observed; final_test untouched for tuning.",
        "observations": {
            "dev_v2_minus_v1": dev_v2-dev_v1,
            "validation_v2_minus_random": val_v2-val_base,
            "final_test_v2_minus_random": test_v2-test_base,
            "final_test_v2_minus_v1": test_v2-test_v1,
        },
        "limitations":[
            "Toy 16-bit ciphers only; no real-world cryptographic target.",
            "No SAT/SMT solver installed; methods are heuristic search (honestly labeled).",
            "Small case/seed counts; confidence intervals are approximate.",
            "v2 is a minor heuristic variant, not a proven invention or break.",
            "No independent replication.",
        ],
        "status":"COMPLETE_TOY_BENCHMARK",
    }

    out = ROOT / 'crypton' / 'reports' / 'benchmark_v2'
    out.mkdir(parents=True, exist_ok=True)
    (out/'benchmark_v2_results.json').write_text(json.dumps(report, indent=2))
    # save frozen spec without leaking in name but include keys (authorized toy benchmark reproducibility)
    (out/'benchmark_v2_frozen_spec.json').write_text(json.dumps(bench, indent=2))
    manifest={}
    for fp in sorted(out.rglob('*.json')):
        if fp.name=='manifest_sha256.json': continue
        manifest[str(fp.relative_to(out))]=hashlib.sha256(fp.read_bytes()).hexdigest()
    (out/'manifest_sha256.json').write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"status":report['status'],"elapsed":report['elapsed_seconds'],"obs":report['observations'],
                      "final_test_v2": splits['final_test']['constraint_guided_v2_candidate']['pooled_success_rate'],
                      "final_test_random": splits['final_test']['random_search_baseline']['pooled_success_rate']}, indent=2))
    return 0

if __name__=='__main__':
    raise SystemExit(main())
