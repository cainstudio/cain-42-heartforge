"""Causal ablation for toy SPN key-recovery (authorized synthetic only).

Primary metric: TRUE_KEY_SUCCESS. Also reports ORACLE_MATCH/FALSE_POSITIVE/FAILURE.
"""
from __future__ import annotations
import hashlib, json, random, time
from pathlib import Path
from typing import Dict, List
from crypton.toy_ciphers import toy_spn_encrypt as _encrypt
from crypton.benchmark_v2 import Instance, score_key, _ddt_ranked_deltas, _ci95
from crypton.benchmark_v3 import make_split_v3

def _local_refine(inst: Instance, budget: int, rng: random.Random, seeds: List[int]) -> Dict:
    tried=set(); guesses=0
    # score seeds
    scored=[]
    for k in seeds:
        k=k&0xFFFF
        if k in tried or guesses>=budget: continue
        tried.add(k); guesses+=1
        if score_key(inst,k):
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key,"oracle_match":True,"true_key":k==inst.key}
        ct=_encrypt(inst.plaintext,k,rounds=inst.rounds)
        scored.append((16-(ct^inst.ciphertext).bit_count(), k))
    scored.sort(reverse=True)
    for _s,k in scored:
        for delta in range(1, budget-guesses+1):
            cand=(k^delta)&0xFFFF
            if cand in tried: continue
            tried.add(cand); guesses+=1
            if score_key(inst,cand):
                return {"ok":True,"guesses":guesses,"found_key":cand,"false_positive":cand!=inst.key,"oracle_match":True,"true_key":cand==inst.key}
            if guesses>=budget: break
        if guesses>=budget: break
    while guesses < budget:
        k=rng.randrange(0,1<<16)
        if k in tried: continue
        tried.add(k); guesses+=1
        if score_key(inst,k):
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key,"oracle_match":True,"true_key":k==inst.key}
    return {"ok":False,"guesses":guesses,"found_key":None,"false_positive":False,"oracle_match":False,"true_key":False}

def _random_seeds(rng: random.Random, n: int) -> List[int]:
    return [rng.randrange(0,1<<16) for _ in range(n)]

def _ddt_seeds(ranked_deltas: List[int], rng: random.Random, n: int) -> List[int]:
    out=[]
    for dx in ranked_deltas[:8]:
        for hi in range(0,256):
            out.append(((hi<<8) ^ (dx*0x11) ) & 0xFFFF)
    rng.shuffle(out)
    return out[:n]

def m_ddt_ranking_no_refinement(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    # ranking only: try DDT-seeded candidates in order, no local refinement
    tried=set(); guesses=0
    for k in _ddt_seeds(ranked_deltas, rng, budget) + _random_seeds(rng,budget):
        if k in tried: continue
        tried.add(k); guesses+=1
        if score_key(inst,k):
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key,"oracle_match":True,"true_key":k==inst.key}
        if guesses>=budget: break
    return {"ok":False,"guesses":guesses,"found_key":None,"false_positive":False,"oracle_match":False,"true_key":False}

def m_random_ranking_no_refinement(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    tried=set(); guesses=0
    while guesses<budget:
        k=rng.randrange(0,1<<16)
        if k in tried: continue
        tried.add(k); guesses+=1
        if score_key(inst,k):
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key,"oracle_match":True,"true_key":k==inst.key}
    return {"ok":False,"guesses":guesses,"found_key":None,"false_positive":False,"oracle_match":False,"true_key":False}

def m_local_refinement_only(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    # random seeds then local refinement (no DDT ranking)
    seeds=_random_seeds(rng, max(32,budget//4))
    return _local_refine(inst,budget,rng,seeds)

def m_random_ranking_plus_refinement(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    seeds=_random_seeds(rng, max(32,budget//4))
    return _local_refine(inst,budget,rng,seeds)

def m_ddt_ranking_plus_refinement(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    seeds=_ddt_seeds(ranked_deltas, rng, max(32,budget//4))
    return _local_refine(inst,budget,rng,seeds)

def m_beam_ddt_reference(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    # existing beam_ddt-like: DDT seeds + score + local refinement
    tried=set(); guesses=0
    candidates=_ddt_seeds(ranked_deltas, rng, 2048)
    beam=candidates[:min(len(candidates), max(32,budget//4))]
    scored=[]
    for k in beam:
        if guesses>=budget: break
        if k in tried: continue
        tried.add(k); guesses+=1
        if score_key(inst,k):
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key,"oracle_match":True,"true_key":k==inst.key}
        ct=_encrypt(inst.plaintext,k,rounds=inst.rounds)
        scored.append((16-(ct^inst.ciphertext).bit_count(), k))
    scored.sort(reverse=True)
    for _s,k in scored:
        for delta in range(1, budget-guesses+1):
            cand=(k^delta)&0xFFFF
            if cand in tried: continue
            tried.add(cand); guesses+=1
            if score_key(inst,cand):
                return {"ok":True,"guesses":guesses,"found_key":cand,"false_positive":cand!=inst.key,"oracle_match":True,"true_key":cand==inst.key}
            if guesses>=budget: break
        if guesses>=budget: break
    while guesses < budget:
        k=rng.randrange(0,1<<16)
        if k in tried: continue
        tried.add(k); guesses+=1
        if score_key(inst,k):
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key,"oracle_match":True,"true_key":k==inst.key}
    return {"ok":False,"guesses":guesses,"found_key":None,"false_positive":False,"oracle_match":False,"true_key":False}

METHODS = {
    "ddt_ranking_no_refinement": m_ddt_ranking_no_refinement,
    "random_ranking_no_refinement": m_random_ranking_no_refinement,
    "local_refinement_only_random_seeds": m_local_refinement_only,
    "random_ranking_plus_refinement": m_random_ranking_plus_refinement,
    "ddt_ranking_plus_refinement": m_ddt_ranking_plus_refinement,
    "beam_ddt_reference": m_beam_ddt_reference,
}

def run(seed=10,budget=2048):
    split=make_split_v3(seed=seed,n_train=8,n_val=6,n_final=20,rounds=2)
    ranked=_ddt_ranked_deltas(split['train'])
    out={"seed":seed,"budget":budget,"methods":{}}
    for name,fn in METHODS.items():
        per=[]
        for i,inst in enumerate(split['final_test']):
            rng=random.Random(f"causal|{seed}|{name}|{i}")
            per.append(fn(inst,budget,rng,ranked))
        n=len(per)
        out['methods'][name]={
            'true_key_success_rate':sum(1 for r in per if r['true_key'])/n,
            'oracle_match_rate':sum(1 for r in per if r['oracle_match'])/n,
            'false_positive_rate':sum(1 for r in per if r['false_positive'])/n,
            'failure_rate':sum(1 for r in per if (not r['oracle_match']))/n,
            'mean_guesses':sum(r['guesses'] for r in per)/n,
            'n':n,
        }
    return out

def main():
    seeds=[10,11,12,13,14]
    runs=[run(seed=s,budget=2048) for s in seeds]
    agg={}
    for name in METHODS:
        tk=[r['methods'][name]['true_key_success_rate'] for r in runs]
        om=[r['methods'][name]['oracle_match_rate'] for r in runs]
        fp=[r['methods'][name]['false_positive_rate'] for r in runs]
        agg[name]={'true_key_mean':sum(tk)/len(tk),'true_key_per_seed':tk,'oracle_mean':sum(om)/len(om),'fp_mean':sum(fp)/len(fp)}
    res={'experiment':'CRYPTON_CAUSAL_ABLATION_V1','seeds':seeds,'budget':2048,'aggregate':agg,'runs':runs}
    out=Path('crypton/reports/benchmark_v3/CAUSAL_ABLATION.json')
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(res,indent=2))
    print(json.dumps(agg,indent=2))

if __name__=='__main__':
    main()
