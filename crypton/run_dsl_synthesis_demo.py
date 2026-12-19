#!/usr/bin/env python3
"""DSL synthesis demo on toy SPN (authorized). Saves raw per-instance JSONL."""
from __future__ import annotations
import json, random, hashlib, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from crypton.benchmark_v3 import make_split_v3
from crypton.benchmark_v2 import _ddt_ranked_deltas
from crypton.raw_records import write_records, aggregate
from crypton.dsl_synthesis import ProgramArchive, generate_candidates, execute_program

OUT=ROOT/'crypton/reports/dsl_synthesis'
OUT.mkdir(parents=True, exist_ok=True)
SEEDS=[10,11,12]
BUDGET=2048

def eval_program(prog, seeds, budget):
    records=[]
    for s in seeds:
        split=make_split_v3(seed=s,n_train=8,n_val=6,n_final=20,rounds=2)
        ranked=_ddt_ranked_deltas(split['train'])
        for i,inst in enumerate(split['final_test']):
            rng=random.Random(f"dsl|{s}|{prog['id']}|{i}")
            found,guesses,oracle = execute_program(prog, inst, budget, rng, ranked)
            true_ok=(found==inst.key)
            records.append({
                "experiment_id":"DSL_SYNTHESIS_DEMO","generation":1,"system":"dsl","candidate_id":prog['id'],
                "method":prog['id'],"seed":s,"instance_index":i,"instance_id":inst.instance_id,
                "benchmark_version":"toy_spn_v1","config_hash":prog['structural_hash'],
                "true_key":inst.key,"predicted_key":found,"true_key_success":bool(true_ok),
                "oracle_match":bool(oracle),"false_positive":bool(oracle and not true_ok),"failure":bool(not oracle),
                "guesses":guesses,"compute_budget":budget,"runtime_s":0.0,"strategy_source_hash":prog['structural_hash']
            })
    return records

def main():
    rng=random.Random(42)
    archive=ProgramArchive()
    cands=generate_candidates(rng, archive, n=6, evidence={'refinement_helped':True})
    # ensure duplicates rejected
    dup = generate_candidates(rng, archive, n=3, evidence={'refinement_helped':True}) # will avoid existing
    all_records=[]; results=[]
    for prog in cands:
        recs=eval_program(prog, SEEDS, BUDGET)
        agg=aggregate(recs)
        results.append({"program":prog,"aggregate":agg})
        all_records.extend(recs)
    write_records(OUT/'raw_records.jsonl', all_records)
    summary={"n_candidates":len(cands),"n_unique_in_archive":len(archive),"seeds":SEEDS,"budget":BUDGET,
             "results":results,
             "note":"Limited DSL composition demo (not open-ended invention proof). Authorized toy SPN only."}
    (OUT/'summary.json').write_text(json.dumps(summary, indent=2))
    (OUT/'archive.json').write_text(json.dumps(list(archive.by_hash.values()), indent=2))
    print(json.dumps({"candidates":len(cands),"archive":len(archive),"total_records":len(all_records),"top_true_key":[r['aggregate']['true_key_success_rate'] for r in results]}))

if __name__=='__main__':
    main()
