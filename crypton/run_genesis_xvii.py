#!/usr/bin/env python3
"""Genesis XVII: 3-arm, 3-gen, matched DSL experiment. Pilot (3 seeds)."""
from __future__ import annotations
import json, random, hashlib, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from crypton.benchmark_v3 import make_split_v3
from crypton.benchmark_v2 import _ddt_ranked_deltas
from crypton.raw_records import write_records, aggregate
from crypton.dsl_synthesis import ProgramArchive, generate_candidates, execute_program, make_program

OUT=ROOT/'crypton/reports/genesis_xvii'
OUT.mkdir(parents=True, exist_ok=True)
SEEDS=[10,11,12]
BUDGET=2048
GENS=3
CANDS_PER_GEN=4

FROZEN_SET=[
    make_program('random',0.02,12,'local_xor_delta',hypothesis='frozen baseline'),
    make_program('random',0.02,8,'local_xor_delta',hypothesis='frozen variant'),
    make_program('ddt_ranked',0.02,12,'local_xor_delta',hypothesis='frozen ddt'),
    make_program('random',0.05,12,'local_xor_delta',hypothesis='frozen larger seed frac'),
]

def eval_prog(prog, split_name, instances, ranked, budget, seed, arm, gen):
    recs=[]
    for i,inst in enumerate(instances):
        rng=random.Random(f"gxvii|{arm}|{gen}|{seed}|{split_name}|{prog['id']}|{i}")
        found,guesses,oracle = execute_program(prog, inst, budget, rng, ranked)
        true_ok=(found==inst.key)
        recs.append({
            "experiment_id":"GENESIS_XVII","arm":arm,"generation":gen,"candidate_id":prog['id'],
            "method":prog['id'],"seed":seed,"split":split_name,"instance_index":i,"instance_id":inst.instance_id,
            "benchmark_version":"toy_spn_v1","config_hash":prog['structural_hash'],
            "true_key":inst.key,"predicted_key":found,"true_key_success":bool(true_ok),
            "oracle_match":bool(oracle),"false_positive":bool(oracle and not true_ok),"failure":bool(not oracle),
            "guesses":guesses,"compute_budget":budget,"runtime_s":0.0,"strategy_source_hash":prog['structural_hash']
        })
    return recs

def run_arm(arm, inherit, seeds=SEEDS):
    all_records=[]; gen_summaries=[]; archive=ProgramArchive()
    evidence={'refinement_helped':True}
    for g in range(1,GENS+1):
        # generate candidates
        if arm=='A_frozen':
            cands=list(FROZEN_SET)
        else:
            rng=random.Random(f"gen|{arm}|{g}")
            # pass evidence only if inherit
            ev = evidence if (inherit and g>1) else {'refinement_helped':True}
            cands = generate_candidates(rng, archive, n=CANDS_PER_GEN, evidence=ev)
            # ensure we have enough
            while len(cands) < CANDS_PER_GEN:
                cands.append(make_program('random',0.02,12,'local_xor_delta',hypothesis='pad'))
        # evaluate per seed
        cand_results=[]
        for prog in cands:
            val_recs=[]; test_recs=[]
            for s in seeds:
                split=make_split_v3(seed=s,n_train=8,n_val=6,n_final=20,rounds=2)
                ranked=_ddt_ranked_deltas(split['train'])
                val_recs += eval_prog(prog,'validation',split['validation'],ranked,BUDGET,s,arm,g)
                test_recs += eval_prog(prog,'final_test',split['final_test'],ranked,BUDGET,s,arm,g)
            val_agg=aggregate(val_recs); test_agg=aggregate(test_recs)
            cand_results.append({'program':{k:prog[k] for k in ['id','seed_source','seed_frac','refine_top','refine_mode','parent','hypothesis','structural_hash']},
                                 'val':val_agg,'test':test_agg})
            all_records += val_recs + test_recs
        # select best by validation
        best=max(cand_results, key=lambda x:(x['val']['true_key_success_rate'],-x['val']['failure_rate']))
        # update evidence for inheriting arm
        if inherit:
            evidence={'refinement_helped': best['val']['true_key_success_rate']>0.0,
                      'best_config': best['program']}
        gen_summaries.append({'generation':g,'n_candidates':len(cands),'best_by_val':best['program']['id'],
                              'best_val_true_key':best['val']['true_key_success_rate'],
                              'best_test_true_key':best['test']['true_key_success_rate'],
                              'inherited_evidence': (evidence if inherit else None),
                              'candidates':cand_results})
    return all_records, gen_summaries

def main():
    arms={}
    raw_all=[]
    for arm, inherit in [('A_frozen',False),('B_evolving_inheritance',True),('C_evolving_no_inheritance',False)]:
        recs, gs = run_arm(arm, inherit)
        arms[arm]={'generations':gs,'n_records':len(recs)}
        raw_all += recs
        write_records(OUT/f'raw_{arm}.jsonl', recs)
    # summary
    summary={'experiment':'GENESIS_XVII','seeds':SEEDS,'budget':BUDGET,'generations':GENS,'cands_per_gen':CANDS_PER_GEN,'arms':{}}
    for arm,gs in arms.items():
        summary['arms'][arm]={
            'per_generation':[{'gen':g['generation'],'best_val':g['best_val_true_key'],'best_test':g['best_test_true_key'],'best_id':g['best_by_val']} for g in gs['generations']],
            'mean_best_test': sum(g['best_test_true_key'] for g in gs['generations'])/len(gs['generations'])
        }
    (OUT/'summary.json').write_text(json.dumps(summary, indent=2))
    (OUT/'full_results.json').write_text(json.dumps(arms, indent=2))
    print(json.dumps(summary['arms'], indent=2))

if __name__=='__main__':
    main()
