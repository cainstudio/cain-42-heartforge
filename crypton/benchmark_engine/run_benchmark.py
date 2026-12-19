#!/usr/bin/env python3
"""Frozen toy-cipher benchmark: constraint-guided search vs random search.

Authorized self-defined toy ciphers only. NOT real cryptanalysis of real ciphers.
"""
from __future__ import annotations
import json, hashlib, time, random, os, sys
from pathlib import Path
from typing import Dict, Any, List, Tuple, Callable

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from crypton.benchmark_engine.toy_cipher_benchmark import make_frozen_benchmark
from crypton.cryptanalysis.toy_ciphers.toy_spn import encrypt_block as spn_enc
from crypton.cryptanalysis.toy_ciphers.toy_feistel import encrypt_block as fei_enc

EncryptFn = Callable[[int,int,int], int]

def get_cipher(name: str) -> EncryptFn:
    return spn_enc if name == 'toy_spn' else fei_enc

def score_key(enc: EncryptFn, rounds: int, key: int, pairs: List[Dict[str,int]]) -> Tuple[int,int]:
    """Returns (exact_matches, nibble_match_score). Higher is better."""
    exact = 0
    nib = 0
    for p in pairs:
        ct = enc(p['pt'], key, rounds)
        target = p['ct']
        if ct == target:
            exact += 1
        x = ct ^ target
        # count matching nibbles (0 diff nibble)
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
    return {"method":"random_search","found":found is not None,"found_key":found,"evals":evals,"best":best}

def constraint_guided_search(enc: EncryptFn, case: Dict[str,Any], budget: int, rng: random.Random) -> Dict[str,Any]:
    """Constraint-guided local search: score by output-nibble consistency, mutate/beam.
    Not SAT/SMT solver (unavailable); this is an honest constraint-guided heuristic.
    """
    best_k = rng.randrange(0, 2**case['key_bits'])
    best_s = score_key(enc, case['rounds'], best_k, case['pairs'])
    evals = 1
    if best_s[0] == len(case['pairs']):
        return {"method":"constraint_guided_search","found":True,"found_key":best_k,"evals":evals,"best":best_s}
    # beam of promising candidates
    beam: List[Tuple[Tuple[int,int], int]] = [(best_s, best_k)]
    seen = {best_k}
    while evals < budget:
        # expand from best in beam
        beam.sort(reverse=True)
        base_s, base_k = beam[0]
        # generate neighbors by flipping 1-4 bits (constraint-guided local moves)
        for nflip in (1,1,2,4,8):
            if evals >= budget: break
            k = base_k
            for _ in range(nflip):
                k ^= 1 << rng.randrange(case['key_bits'])
            k &= (2**case['key_bits']) - 1
            if k in seen:
                continue
            seen.add(k)
            s = score_key(enc, case['rounds'], k, case['pairs'])
            evals += 1
            if s > best_s:
                best_s, best_k = s, k
            beam.append((s,k))
            if len(beam) > 32:
                beam.sort(reverse=True)
                beam = beam[:16]
            if s[0] == len(case['pairs']):
                return {"method":"constraint_guided_search","found":True,"found_key":k,"evals":evals,"best":s}
        # occasional random restart to avoid local trap
        if evals < budget:
            k = rng.randrange(0, 2**case['key_bits'])
            if k not in seen:
                seen.add(k)
                s = score_key(enc, case['rounds'], k, case['pairs'])
                evals += 1
                if s > best_s:
                    best_s, best_k = s, k
                beam.append((s,k))
                if s[0] == len(case['pairs']):
                    return {"method":"constraint_guided_search","found":True,"found_key":k,"evals":evals,"best":s}
    return {"method":"constraint_guided_search","found":False,"found_key":None,"evals":evals,"best":best_s}

def random_search_negative_control(enc: EncryptFn, case: Dict[str,Any], budget: int, rng: random.Random) -> Dict[str,Any]:
    """Negative control: search against random-oracle outputs (no structure to exploit)."""
    # replace ciphertexts with random values (structureless)
    fake = dict(case)
    fake['pairs'] = [{"pt": p['pt'], "ct": rng.randrange(0,0x10000)} for p in case['pairs']]
    res = constraint_guided_search(enc, fake, budget, rng)
    res['method'] = 'constraint_guided_negative_control_random_oracle'
    res['note'] = 'Negative control: targets are random outputs; success should be near-random.'
    return res


def main():
    out = ROOT / 'crypton' / 'reports' / 'toy_benchmark_v1'
    out.mkdir(parents=True, exist_ok=True)
    bench = make_frozen_benchmark(seed=20261219)
    budget = 1024  # equal compute budget (key evaluations) per case per method
    master_rng = random.Random(42)

    # materialize ciphertexts
    for case in bench['cases']:
        enc = get_cipher(case['cipher'])
        for p in case['pairs']:
            p['ct'] = enc(p['pt'], case['key'], case['rounds'])

    results = []
    t0 = time.time()
    for case in bench['cases']:
        enc = get_cipher(case['cipher'])
        # independent RNG streams per method/case for fairness
        r1 = random.Random(master_rng.randrange(10**9))
        r2 = random.Random(master_rng.randrange(10**9))
        r3 = random.Random(master_rng.randrange(10**9))
        a = random_search(enc, case, budget, r1)
        b = constraint_guided_search(enc, case, budget, r2)
        c = random_search_negative_control(enc, case, budget, r3)
        # don't leak key in per-case result except correctness check
        for r in (a,b,c):
            r['correct'] = (r.get('found_key') == case['key']) if r.get('found') else False
            r.pop('found_key', None)
        results.append({
            "case_id": case['case_id'], "cipher": case['cipher'], "rounds": case['rounds'], "key_bits": case['key_bits'],
            "random_search": a, "constraint_guided_search": b, "negative_control": c
        })

    def agg(method_key):
        rows = [r[method_key] for r in results]
        return {
            "n": len(rows),
            "found_rate": sum(1 for x in rows if x['found'])/len(rows),
            "correct_rate": sum(1 for x in rows if x['correct'])/len(rows),
            "mean_evals": sum(x['evals'] for x in rows)/len(rows),
        }

    summary = {
        "experiment": "crypton_toy_cipher_frozen_benchmark_v1",
        "timestamp_unix": time.time(),
        "elapsed_seconds": round(time.time()-t0,4),
        "budget_evals_per_case": budget,
        "equal_compute_budget": True,
        "n_cases": len(results),
        "aggregate": {
            "random_search": agg('random_search'),
            "constraint_guided_search": agg('constraint_guided_search'),
            "negative_control_random_oracle": agg('negative_control'),
        },
        "notes": [
            "Authorized self-defined toy ciphers only (toy SPN 4 rounds, toy Feistel 4 rounds, 16-bit keys).",
            "Constraint-guided search is a heuristic local/beam search (no SAT/SMT solver installed); labeled honestly.",
            "Equal budget = same max key-candidate evaluations per case/method.",
            "Negative control uses random-oracle outputs; structure-guided method should not outperform random meaningfully.",
            "Small sample (10 cases) and tiny key space; not a real cryptanalytic result."
        ],
        "results": results,
    }

    (out/'benchmark_results.json').write_text(json.dumps(summary, indent=2))
    (out/'benchmark_spec.json').write_text(json.dumps(bench, indent=2))
    manifest = {}
    for fp in sorted(out.rglob('*.json')):
        if fp.name == 'manifest_sha256.json': continue
        manifest[str(fp.relative_to(out))] = hashlib.sha256(fp.read_bytes()).hexdigest()
    (out/'manifest_sha256.json').write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"status":"ok","elapsed":summary['elapsed_seconds'],"aggregate":summary['aggregate']}, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
