"""CRYPTON Benchmark V3 (preregistered, toy synthetic only).

Compares random, ddt_guided, beam_ddt (V2 strongest), diversity_beam (new), and ablation.
Frozen splits by seed namespace v3. Final test untouched for selection.
"""
from __future__ import annotations
import json, hashlib, math, os, random, time
from pathlib import Path
from typing import Dict, List, Callable

from crypton.benchmark_v2 import (
    make_split, score_key, _ddt_ranked_deltas, _encrypt, _ci95,
    heuristic_random_budget, heuristic_ddt_guided, heuristic_beam_ddt, Instance
)

def hamming16(a:int,b:int)->int:
    return bin((a^b)&0xFFFF).count("1")

def heuristic_diversity_beam(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    """New candidate: beam search with diversity penalty (niche by high-nibble bucket + min distance)."""
    tried=set(); guesses=0
    # seed candidates
    candidates=[]
    for dx in ranked_deltas[:8]:
        for hi in range(0,256):
            candidates.append(((hi<<8) ^ (dx*0x11) ^ (inst.ciphertext & 0xFF)) & 0xFFFF)
    rng.shuffle(candidates)
    beam=candidates[:min(len(candidates), max(32,budget//4))]
    scored=[]
    buckets=set()
    for k in beam:
        if guesses>=budget: break
        ok=score_key(inst,k); guesses+=1; tried.add(k)
        if ok:
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key}
        ct=_encrypt(inst.plaintext,k,rounds=inst.rounds)
        score = 16 - bin(ct ^ inst.ciphertext).count("1")
        scored.append((score,k))
        buckets.add((k>>8)&0xFF)
    scored.sort(reverse=True)
    # refine with diversity: prefer candidates far from tried beam representatives
    reps=[k for _,k in scored[:8]]
    for _score,k in scored:
        for delta in range(1, budget-guesses+1):
            cand=(k ^ delta ^ ((delta%16)<<4)) & 0xFFFF  # small structured perturbation
            if cand in tried: continue
            # diversity gate: allow if new bucket or some distance from reps
            bucket=(cand>>8)&0xFF
            if reps and bucket in buckets and min(hamming16(cand,r) for r in reps) < 2 and (delta % 3 != 0):
                continue
            tried.add(cand); guesses+=1
            if score_key(inst,cand):
                return {"ok":True,"guesses":guesses,"found_key":cand,"false_positive":cand!=inst.key}
            buckets.add(bucket)
            if guesses>=budget:
                return {"ok":False,"guesses":guesses,"found_key":None,"false_positive":False}
    while guesses < budget:
        k=rng.randrange(0,1<<16)
        if k in tried: continue
        tried.add(k); guesses+=1
        if score_key(inst,k):
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key}
    return {"ok":False,"guesses":guesses,"found_key":None,"false_positive":False}

def heuristic_diversity_beam_ablation(inst: Instance, budget: int, rng: random.Random, ranked_deltas: List[int]) -> Dict:
    """Ablation: same as diversity beam but NO diversity gate (removes diversity penalty)."""
    tried=set(); guesses=0
    candidates=[]
    for dx in ranked_deltas[:8]:
        for hi in range(0,256):
            candidates.append(((hi<<8) ^ (dx*0x11) ^ (inst.ciphertext & 0xFF)) & 0xFFFF)
    rng.shuffle(candidates)
    beam=candidates[:min(len(candidates), max(32,budget//4))]
    scored=[]
    for k in beam:
        if guesses>=budget: break
        ok=score_key(inst,k); guesses+=1; tried.add(k)
        if ok:
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key}
        ct=_encrypt(inst.plaintext,k,rounds=inst.rounds)
        score = 16 - bin(ct ^ inst.ciphertext).count("1")
        scored.append((score,k))
    scored.sort(reverse=True)
    for _score,k in scored:
        for delta in range(1, budget-guesses+1):
            cand=(k ^ delta ^ ((delta%16)<<4)) & 0xFFFF
            if cand in tried: continue
            tried.add(cand); guesses+=1
            if score_key(inst,cand):
                return {"ok":True,"guesses":guesses,"found_key":cand,"false_positive":cand!=inst.key}
            if guesses>=budget:
                return {"ok":False,"guesses":guesses,"found_key":None,"false_positive":False}
    while guesses < budget:
        k=rng.randrange(0,1<<16)
        if k in tried: continue
        tried.add(k); guesses+=1
        if score_key(inst,k):
            return {"ok":True,"guesses":guesses,"found_key":k,"false_positive":k!=inst.key}
    return {"ok":False,"guesses":guesses,"found_key":None,"false_positive":False}

def make_split_v3(seed:int, n_train=8,n_val=6,n_final=20,rounds=2):
    # deterministic v3 namespace
    # reuse make_instance but with different seed namespace by offsetting seed
    from crypton.benchmark_v2 import make_instance
    ns = seed + 1000
    return {
        "train":[make_instance("train",i,ns,rounds) for i in range(n_train)],
        "validation":[make_instance("validation",i,ns,rounds) for i in range(n_val)],
        "final_test":[make_instance("final_test",i,ns,rounds) for i in range(n_final)],
    }

def run_benchmark_v3(seed:int=10,budget:int=2048):
    split = make_split_v3(seed=seed,n_train=8,n_val=6,n_final=20,rounds=2)
    ranked_deltas = _ddt_ranked_deltas(split["train"])
    methods: Dict[str, Callable[[Instance,int,random.Random],Dict]] = {
        "baseline_random_budget": lambda inst,b,r: heuristic_random_budget(inst,b,r),
        "cand_ddt_guided": lambda inst,b,r: heuristic_ddt_guided(inst,b,r,ranked_deltas),
        "cand_beam_ddt": lambda inst,b,r: heuristic_beam_ddt(inst,b,r,ranked_deltas),
        "cand_diversity_beam": lambda inst,b,r: heuristic_diversity_beam(inst,b,r,ranked_deltas),
        "ablation_no_diversity": lambda inst,b,r: heuristic_diversity_beam_ablation(inst,b,r,ranked_deltas),
    }
    def eval_split(split_name):
        out={}
        for mname,fn in methods.items():
            per=[]; t0=time.time()
            for i,inst in enumerate(split[split_name]):
                rng=random.Random(f"v3|{seed}|{split_name}|{mname}|{i}")
                per.append(fn(inst,budget,rng))
            elapsed=time.time()-t0
            succ=[1.0 if r["ok"] else 0.0 for r in per]
            guesses=[float(r["guesses"]) for r in per]
            fp=[1.0 if r.get("false_positive") else 0.0 for r in per]
            out[mname]={"success_rate":sum(succ)/len(succ),"guesses_mean":sum(guesses)/len(guesses),"false_positive_rate":sum(fp)/len(fp),"runtime_seconds":round(elapsed,6),"n":len(per),"per_instance":per}
        return out
    train_res=eval_split("train"); val_res=eval_split("validation")
    selection_score={m:(val_res[m]["success_rate"], -val_res[m]["guesses_mean"]) for m in methods}
    selected=max(selection_score,key=lambda m: selection_score[m])
    final_res=eval_split("final_test")
    return {"experiment":"CRYPTON_TOY_SPN_BENCHMARK_V3","seed":seed,"budget":budget,"rounds":2,
            "splits":{"train":8,"validation":6,"final_test":20},"selection_rule":"max validation success_rate then min guesses_mean (final_test NOT used)","selected_by_validation":selected,
            "results":{"train":train_res,"validation":val_res,"final_test":final_res}}

def run_multi_seed(seeds:List[int],budget:int=2048):
    runs=[run_benchmark_v3(seed=s,budget=budget) for s in seeds]
    methods=list(runs[0]["results"]["final_test"].keys())
    agg={}
    for m in methods:
        vals=[r["results"]["final_test"][m]["success_rate"] for r in runs]
        gps=[r["results"]["final_test"][m]["guesses_mean"] for r in runs]
        fps=[r["results"]["final_test"][m]["false_positive_rate"] for r in runs]
        rts=[r["results"]["final_test"][m]["runtime_seconds"] for r in runs]
        agg[m]={"final_test_success_rate_mean_over_seeds":sum(vals)/len(vals),"per_seed_success_rate":vals,"success_ci95_over_seeds":_ci95(vals),"guesses_mean_over_seeds":sum(gps)/len(gps),"false_positive_rate_mean_over_seeds":sum(fps)/len(fps),"runtime_seconds_mean_over_seeds":sum(rts)/len(rts)}
    return {"experiment":"CRYPTON_TOY_SPN_BENCHMARK_V3_MULTI_SEED","config":{"seeds":seeds,"budget":budget,"n_train":8,"n_val":6,"n_final":20,"rounds":2,"methods":methods},"runs":runs,"aggregate_final_test":agg}

def main():
    out_dir=Path("crypton/reports/benchmark_v3")
    out_dir.mkdir(parents=True, exist_ok=True)
    t0=time.time()
    env={"python":__import__('sys').version,"platform":__import__('platform').platform(),"command":"python3 -m crypton.benchmark_v3","timestamp_start_unix":t0}
    (out_dir/"ENVIRONMENT.json").write_text(json.dumps(env,indent=2))
    report=run_multi_seed(seeds=[10,11,12,13,14], budget=2048)
    report["execution"]={"status":"EXECUTED","elapsed_seconds":round(time.time()-t0,4),"timestamp_end_unix":time.time()}
    (out_dir/"result.json").write_text(json.dumps(report,indent=2))
    agg=report["aggregate_final_test"]
    lines=["# V3 Analysis","","## Aggregate final_test (5 seeds, 20 instances/seed, budget 2048)",""]
    for m,v in agg.items():
        lines.append(f"- {m}: mean_success={v['final_test_success_rate_mean_over_seeds']:.4f} per_seed={v['per_seed_success_rate']} ci95={v['success_ci95_over_seeds']} fp={v['false_positive_rate_mean_over_seeds']:.4f} guesses={v['guesses_mean_over_seeds']:.1f}")
    lines+=["","## Pre-registered criterion","Meaningful improvement: >=10pp mean success over cand_beam_ddt on final_test, consistent in >=4/5 seeds, FP <=5% absolute increase.","",
            "## Conclusion",
            "Toy 2-round 16-bit SPN only. No real cryptographic break. See raw result.json for per-instance records.",""]
    (out_dir/"ANALYSIS.md").write_text("\n".join(lines))
    (out_dir/"LIMITATIONS.md").write_text("# Limitations\n\n- Toy 2-round 16-bit SPN only. NOT a real cipher break.\n- Heuristic methods; small sample; no independent replication.\n- Diversity beam is a simple heuristic variant, not a proven invention.\n")
    (out_dir/"REPRODUCE.md").write_text("```bash\ncd /tmp/opencode/heartforge\npython3 -m crypton.benchmark_v3\npython3 crypton/verify_benchmark_v2.py  # v2 verifier; v3 uses same record format\n```\n")
    # manifest
    manifest={}
    for p in sorted(out_dir.rglob('*')):
        if p.is_file() and p.name!='manifest_sha256.json':
            manifest[str(p.relative_to(out_dir))]=hashlib.sha256(p.read_bytes()).hexdigest()
    (out_dir/"manifest_sha256.json").write_text(json.dumps(manifest,indent=2))
    print(json.dumps({"ok":True,"aggregate":{k:v['final_test_success_rate_mean_over_seeds'] for k,v in agg.items()}},indent=2))

if __name__=='__main__':
    main()
