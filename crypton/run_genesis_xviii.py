#!/usr/bin/env python3
"""Genesis XVIII: 5-arm adaptive knowledge pilot."""
from __future__ import annotations
import json, random, hashlib, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from crypton.benchmark_v3 import make_split_v3
from crypton.benchmark_v2 import _ddt_ranked_deltas
from crypton.raw_records import write_records, aggregate
from crypton.dsl_synthesis import ProgramArchive, generate_candidates, execute_program, make_program
from crypton.adaptive_knowledge import make_item, decide

OUT=ROOT/'crypton/reports/genesis_xviii'
OUT.mkdir(parents=True, exist_ok=True)
SEEDS=[10,11,12]; BUDGET=2048; GENS=3; CANDS=4
FROZEN_SET=[make_program('random',0.02,12,'local_xor_delta',hypothesis='frozen'),
            make_program('random',0.02,8,'local_xor_delta',hypothesis='frozen2'),
            make_program('ddt_ranked',0.02,12,'local_xor_delta',hypothesis='frozen3'),
            make_program('random',0.05,12,'local_xor_delta',hypothesis='frozen4')]

def eval_prog(prog, split_name, instances, ranked, budget, seed, arm, gen):
    recs=[]
    for i,inst in enumerate(instances):
        rng=random.Random(f"gxviii|{arm}|{gen}|{seed}|{split_name}|{prog['id']}|{i}")
        found,guesses,oracle = execute_program(prog, inst, budget, rng, ranked)
        true_ok=(found==inst.key)
        recs.append({"experiment_id":"GENESIS_XVIII","arm":arm,"generation":gen,"candidate_id":prog['id'],
            "seed":seed,"split":split_name,"instance_index":i,"instance_id":inst.instance_id,
            "config_hash":prog['structural_hash'],"true_key":inst.key,"predicted_key":found,
            "true_key_success":bool(true_ok),"oracle_match":bool(oracle),
            "false_positive":bool(oracle and not true_ok),"failure":bool(not oracle),
            "guesses":guesses,"compute_budget":budget})
    return recs

def run_arm(arm, policy, seeds=SEEDS):
    all_records=[]; gens=[]; archive=ProgramArchive(); evidence={'refinement_helped':True}
    # compute frozen baseline val for adaptive
    frozen_val=0.0
    for g in range(1,GENS+1):
        if arm=='A_frozen':
            cands=list(FROZEN_SET)
        else:
            rng=random.Random(f"gen|{arm}|{g}")
            if policy=='blind':
                ev=evidence
            elif policy=='adaptive':
                ev=evidence if evidence.get('decision') in ('INHERIT','MODIFY') else {'refinement_helped':True}
            elif policy=='none':
                ev={'refinement_helped':True}
            elif policy=='random':
                ev=evidence if rng.random()<0.5 else {'refinement_helped':True}
            else:
                ev={'refinement_helped':True}
            cands=generate_candidates(rng, archive, n=CANDS, evidence=ev)
            while len(cands)<CANDS: cands.append(make_program('random',0.02,12,'local_xor_delta',hypothesis='pad'))
        cand_results=[]
        for prog in cands:
            val_recs=[]; test_recs=[]
            for s in seeds:
                split=make_split_v3(seed=s,n_train=8,n_val=6,n_final=20,rounds=2)
                ranked=_ddt_ranked_deltas(split['train'])
                val_recs += eval_prog(prog,'validation',split['validation'],ranked,BUDGET,s,arm,g)
                test_recs += eval_prog(prog,'final_test',split['final_test'],ranked,BUDGET,s,arm,g)
            val_agg=aggregate(val_recs); test_agg=aggregate(test_recs)
            cand_results.append({'program':{k:prog[k] for k in ['id','seed_source','seed_frac','refine_top','refine_mode','structural_hash','hypothesis']},'val':val_agg,'test':test_agg})
            all_records += val_recs + test_recs
        best=max(cand_results, key=lambda x:(x['val']['true_key_success_rate'],-x['val']['failure_rate']))
        if arm=='A_frozen': frozen_val=best['val']['true_key_success_rate']
        item=make_item(origin_experiment=arm,candidate_id=best['program']['id'],config_hash=best['program']['structural_hash'],evidence={'val':best['val']},measured_performance=best['val']['true_key_success_rate'],compute_cost=CANDS)
        decision=decide(item, baseline_val=frozen_val, margin=0.0)
        evidence={'refinement_helped':best['val']['true_key_success_rate']>0.0,'best':best['program'],'decision':decision}
        gens.append({'generation':g,'best_id':best['program']['id'],'best_val':best['val']['true_key_success_rate'],'best_test':best['test']['true_key_success_rate'],'decision':decision})
    return all_records, gens

def main():
    arms={}
    raw=[]
    for arm,policy in [('A_frozen','frozen'),('B_blind_inheritance','blind'),('C_adaptive_inheritance','adaptive'),('D_no_inheritance','none'),('E_random_knowledge','random')]:
        recs,gs=run_arm(arm,policy)
        arms[arm]=gs; raw+=recs; write_records(OUT/f'raw_{arm}.jsonl', recs)
    summary={arm:{'mean_best_test':sum(g['best_test'] for g in gs)/len(gs),'gens':gs} for arm,gs in arms.items()}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps({a:summary[a]['mean_best_test'] for a in summary}, indent=2))

if __name__=='__main__': main()
