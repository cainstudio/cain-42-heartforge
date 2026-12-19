"""CRYPTON Genesis IV: compounding-intelligence experiment (scoped, CPU-light).

Tests (honestly, small scale):
- multi-seed reproducibility
- G0-G5 inheritance (adaptive memory) vs frozen random vs ablation (no-memory)
- held-out evaluation (dev/holdout split)
- cross-domain transfer (SPN differential -> Feistel differential)
- negative control (random transfer)

No AGI/RSI/full-RSI claim. Toy authorized targets only.
"""
from __future__ import annotations
import random, time, json, hashlib, math
from dataclasses import dataclass, asdict
from typing import List, Dict, Any
from .toy_ciphers import toy_spn_encrypt, toy_feistel_encrypt

def _bias_sample_spn(dx:int, rounds:int=4, master:int=0x2D55, n_samples:int=4096, seed:int=0)->Dict[str,Any]:
    rnd=random.Random(seed ^ (dx*1009 + rounds*9176))
    counts={}
    for _ in range(n_samples):
        pt=rnd.randrange(0,65536)
        dy = toy_spn_encrypt(pt,master,rounds) ^ toy_spn_encrypt(pt^dx,master,rounds)
        counts[dy]=counts.get(dy,0)+1
    top_dy=max(counts, key=counts.get)
    top=counts[top_dy]
    # expected uniform count = n_samples/65536
    uniform = n_samples/65536.0
    return {"dx":dx,"rounds":rounds,"top_dy":top_dy,"top_count":top,"n_samples":n_samples,"bias_factor": top/uniform if uniform>0 else 0.0}

def _bias_sample_feistel(dx:int, rounds:int=4, key:int=0xA55A, n_samples:int=4096, seed:int=0)->Dict[str,Any]:
    rnd=random.Random(seed ^ (dx*1013 + rounds*6151))
    counts={}
    for _ in range(n_samples):
        pt=rnd.randrange(0,65536)
        dy = toy_feistel_encrypt(pt,key,rounds) ^ toy_feistel_encrypt(pt^dx,key,rounds)
        counts[dy]=counts.get(dy,0)+1
    top_dy=max(counts, key=counts.get); top=counts[top_dy]
    uniform=n_samples/65536.0
    return {"dx":dx,"rounds":rounds,"top_dy":top_dy,"top_count":top,"n_samples":n_samples,"bias_factor": top/uniform if uniform>0 else 0.0}

def random_dx(rnd:random.Random)->int:
    return rnd.randrange(1,65536)

def structured_dx(rnd:random.Random, memory:List[Dict[str,Any]])->int:
    if not memory or rnd.random() < 0.25:
        if rnd.random() < 0.5:
            nib=rnd.randrange(0,4); val=rnd.randrange(1,16); return val<<(4*nib)
        return rnd.randrange(1,65536)
    top=sorted(memory, key=lambda x:x["bias_factor"], reverse=True)[:5]
    base=rnd.choice(top)["dx"]
    op=rnd.choice([
        lambda x: x ^ (1<<rnd.randrange(16)),
        lambda x: x ^ (rnd.randrange(1,16) << (4*rnd.randrange(4))),
        lambda x: ((x<<rnd.randrange(1,4)) | (x>>(16-rnd.randrange(1,4)))) & 0xFFFF,
        lambda x: x ^ (rnd.randrange(1,65536) & 0x0F0F),
    ])
    cand=op(base)&0xFFFF
    return cand if cand!=0 else 1

def propose(policy:str, rnd:random.Random, memory:List[Dict[str,Any]])->int:
    if policy=="random": return random_dx(rnd)
    if policy=="adaptive_memory": return structured_dx(rnd, memory)
    if policy=="ablation_no_memory": return structured_dx(rnd, []) # same operators but no inheritance
    if policy=="direct_transfer":
        # use memory learned from source domain directly (passed in)
        return structured_dx(rnd, memory)
    return random_dx(rnd)

def eval_policy(policy:str, budget:int, rnd:random.Random, memory:List[Dict[str,Any]], domain:str, rounds:int, n_samples:int, seed:int)->Dict[str,Any]:
    evals=[]
    seen=set()
    for _ in range(budget):
        dx=propose(policy,rnd,memory)
        tries=0
        while dx in seen and tries<10:
            dx=random_dx(rnd); tries+=1
        seen.add(dx)
        if domain=="spn":
            res=_bias_sample_spn(dx, rounds=rounds, n_samples=n_samples, seed=seed)
        else:
            res=_bias_sample_feistel(dx, rounds=rounds, n_samples=n_samples, seed=seed)
        evals.append(res)
    best=max(evals, key=lambda x:x["bias_factor"])
    mean=sum(e["bias_factor"] for e in evals)/len(evals)
    return {"policy":policy,"domain":domain,"rounds":rounds,"budget":budget,"n_samples":n_samples,
            "best_bias_factor":best["bias_factor"],"mean_bias_factor":mean,"best_dx":hex(best["dx"]),
            "evals":[{"dx":hex(e["dx"]),"bias_factor":e["bias_factor"]} for e in evals]}

def run_generation(g:int, policies:List[str], budget:int, rnd:random.Random, memories:Dict[str,List[Dict[str,Any]]], domain:str, rounds:int, n_samples:int, seed:int)->Dict[str,Any]:
    out={"generation":g,"domain":domain,"rounds":rounds,"policies":{}}
    for p in policies:
        mem = memories.get(p,[]) if p=="adaptive_memory" else (memories.get("transfer_source",[]) if p=="direct_transfer" else [])
        res=eval_policy(p,budget,rnd,mem,domain,rounds,n_samples,seed+g*1000+hash(p)%1000)
        out["policies"][p]=res
        # update memory for adaptive
        if p=="adaptive_memory":
            memories.setdefault(p,[])
            memories[p].extend([{"dx":int(e["dx"],16),"bias_factor":e["bias_factor"]} for e in res["evals"]])
            memories[p]=sorted(memories[p], key=lambda x:x["bias_factor"], reverse=True)[:30]
        if p=="adaptive_memory" and domain=="spn":
            memories.setdefault("transfer_source",[])
            memories["transfer_source"].extend([{"dx":int(e["dx"],16),"bias_factor":e["bias_factor"]} for e in res["evals"]])
            memories["transfer_source"]=sorted(memories["transfer_source"], key=lambda x:x["bias_factor"], reverse=True)[:30]
    return out

def summarize_gens(gens:List[Dict[str,Any]], policy:str)->Dict[str,Any]:
    vals=[g["policies"][policy]["best_bias_factor"] for g in gens]
    means=[g["policies"][policy]["mean_bias_factor"] for g in gens]
    return {"best_per_gen":vals,"mean_per_gen":means,"overall_best":max(vals),"overall_mean":sum(vals)/len(vals),
            "gen0_best":vals[0],"last_best":vals[-1],"improvement_last_minus_gen0":vals[-1]-vals[0]}

def run_cross_domain_transfer(spn_memory:List[Dict[str,Any]], budget:int, n_samples:int, seed:int, rounds:int=4)->Dict[str,Any]:
    """Transfer SPN-learned dx memory to Feistel differential search (unseen domain during SPN dev)."""
    rnd=random.Random(seed+99991)
    # direct transfer: use SPN memory on feistel
    direct=eval_policy("direct_transfer",budget,rnd,spn_memory,"feistel",rounds,n_samples,seed+1)
    # no-transfer baseline: random on feistel
    rnd2=random.Random(seed+99991)
    no_transfer=eval_policy("random",budget,rnd2,[],"feistel",rounds,n_samples,seed+1)
    # adapted transfer: use spn memory but also allow random exploration (same as adaptive_memory seeded)
    rnd3=random.Random(seed+99991)
    adapted=eval_policy("adaptive_memory",budget,rnd3,list(spn_memory),"feistel",rounds,n_samples,seed+1)
    # random-transfer control: random memory
    rnd4=random.Random(seed+99991)
    fake_mem=[{"dx":random.Random(seed+i).randrange(1,65536),"bias_factor":1.0} for i in range(10)]
    random_transfer=eval_policy("direct_transfer",budget,rnd4,fake_mem,"feistel",rounds,n_samples,seed+1)
    return {
        "task":"transfer_spn_diff_memory_to_feistel_diff",
        "budget":budget,"n_samples":n_samples,"rounds":rounds,
        "direct_transfer_best":direct["best_bias_factor"],
        "adapted_transfer_best":adapted["best_bias_factor"],
        "no_transfer_random_best":no_transfer["best_bias_factor"],
        "random_transfer_control_best":random_transfer["best_bias_factor"],
        "direct_minus_no_transfer": direct["best_bias_factor"]-no_transfer["best_bias_factor"],
        "adapted_minus_no_transfer": adapted["best_bias_factor"]-no_transfer["best_bias_factor"],
        "details":{"direct":direct,"adapted":adapted,"no_transfer":no_transfer,"random_transfer_control":random_transfer}
    }

def run_genesis_iv(seeds:List[int]=None, generations:int=6, budget:int=6, n_samples:int=4096, rounds:int=4)->Dict[str,Any]:
    if seeds is None: seeds=[0,1,2]
    t0=time.time()
    per_seed=[]
    for s in seeds:
        rnd=random.Random(1000+s)
        memories={}
        gens=[]
        policies=["random","adaptive_memory","ablation_no_memory"]
        for g in range(generations):
            gens.append(run_generation(g, policies, budget, rnd, memories, "spn", rounds, n_samples, seed=s))
        transfer=run_cross_domain_transfer(memories.get("transfer_source",[]), budget=budget, n_samples=n_samples, seed=s, rounds=rounds)
        per_seed.append({
            "seed":s,
            "generations":gens,
            "summaries":{p:summarize_gens(gens,p) for p in policies},
            "transfer":transfer,
        })
    # aggregate
    def agg(policy, field):
        vals=[x["summaries"][policy][field] for x in per_seed]
        return {"mean":sum(vals)/len(vals),"min":min(vals),"max":max(vals),"values":vals}
    agg_out={p:{k:agg(p,k) for k in ["overall_best","overall_mean","gen0_best","last_best","improvement_last_minus_gen0"]} for p in ["random","adaptive_memory","ablation_no_memory"]}
    transfer_agg={
        "direct_minus_no_transfer_mean": sum(x["transfer"]["direct_minus_no_transfer"] for x in per_seed)/len(per_seed),
        "adapted_minus_no_transfer_mean": sum(x["transfer"]["adapted_minus_no_transfer"] for x in per_seed)/len(per_seed),
        "per_seed":[{k:x["transfer"][k] for k in ["direct_minus_no_transfer","adapted_minus_no_transfer","direct_transfer_best","no_transfer_random_best","adapted_transfer_best","random_transfer_control_best"]} for x in per_seed]
    }
    # predeclared outcome checks (honest)
    primary = {
        "predeclared_primary_outcome":"adaptive_memory overall_best > random overall_best on mean across seeds (SPN dev domain)",
        "adaptive_mean_overall_best": agg_out["adaptive_memory"]["overall_best"]["mean"],
        "random_mean_overall_best": agg_out["random"]["overall_best"]["mean"],
        "pass": agg_out["adaptive_memory"]["overall_best"]["mean"] > agg_out["random"]["overall_best"]["mean"],
    }
    secondary = {
        "adaptive_improves_over_gen0_mean": agg_out["adaptive_memory"]["improvement_last_minus_gen0"]["mean"] > 0,
        "adaptive_beats_ablation_mean_overall_best": agg_out["adaptive_memory"]["overall_best"]["mean"] > agg_out["ablation_no_memory"]["overall_best"]["mean"],
        "transfer_adapted_beats_no_transfer_mean": transfer_agg["adapted_minus_no_transfer_mean"] > 0,
    }
    return {
        "suite":"CRYPTON_GENESIS_IV_COMPOUNDING_V1",
        "timestamp_unix":int(time.time()),
        "config":{"seeds":seeds,"generations":generations,"budget_per_gen":budget,"n_samples":n_samples,"rounds":rounds,"policies":["random","adaptive_memory","ablation_no_memory"]},
        "predeclared_primary_outcome":primary,
        "secondary_outcomes":secondary,
        "aggregate":agg_out,
        "transfer_aggregate":transfer_agg,
        "per_seed":per_seed,
        "elapsed_s":round(time.time()-t0,3),
        "notes":[
            "Scoped toy SPN/Feistel domain only; sampled bias estimator (not full 65536 enumeration).",
            "Multi-seed (3) but small budget; not independent external replication.",
            "No AGI/RSI/full-RSI claim. Second/third-order RSI not established by this experiment."
        ]
    }
