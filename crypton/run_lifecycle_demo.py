#!/usr/bin/env python3
"""Demonstrate full inheritance lifecycle on real ablation evidence (toy)."""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from crypton.promotion_engine import decide_promotion, apply_decision, load_registry, save_registry
from crypton.promotion_verifier import verify_decision
from crypton.experiment_selector import select_candidates

def main():
    # load real ablation results
    abl=json.loads((ROOT/'crypton/reports/benchmark_v3/CAUSAL_ABLATION.json').read_text())
    reg_path=ROOT/'crypton/research/strategy_registry/registry.json'
    reg=load_registry(reg_path)
    # generation 0: selector before
    available=["S-G1-ddt-guided","S-G1-beam-ddt","S-G2-diversity-beam","S-G3-rfls-proposed"]
    # ensure proposed exists
    if not any(s['strategy_id']=='S-G3-rfls-proposed' for s in reg['strategies']):
        reg['strategies'].append({"strategy_id":"S-G3-rfls-proposed","generation":"G3","name":"cand_rfls_refinement_first","status":"PROPOSED","rationale":"Refinement-first local search based on causal ablation (refinement drives gain).","evidence":{},"cost":"low-medium","limitations":["not executed"]})
    sel0=select_candidates(reg, available)
    # evaluate candidate based on ablation: ddt_ranking_plus_refinement vs beam_ddt_reference
    cand="S-G3-rfls-proposed"
    strat=[s for s in reg['strategies'] if s['strategy_id']==cand][0]
    evidence={
        "manifest_verified":True,"tests_passed":True,"equal_compute":True,
        "primary_metric": abl['aggregate']['ddt_ranking_plus_refinement']['true_key_mean'],
        "baseline_primary_metric": abl['aggregate']['beam_ddt_reference']['true_key_mean'],
        "seeds":5,"per_seed_direction":3, # not enough
        "min_improvement":0.10,"independent_verifier_ok":True,
        "metric_type":"TRUE_KEY_SUCCESS","ref":"crypton/reports/benchmark_v3/CAUSAL_ABLATION.json"
    }
    criteria={"min_improvement":0.10,"min_seeds_direction":4,"min_total_seeds":5}
    decision=decide_promotion(strategy=strat,evidence=evidence,criteria=criteria)
    verification=verify_decision(strategy=strat,evidence=evidence,criteria=criteria,decision=decision)
    applied=apply_decision(reg, decision, verifier_approved=verification['ok'])
    # selector after
    sel1=select_candidates(reg, available)
    out={"lifecycle":"PROPOSE->EXPERIMENT->EVALUATE->VERIFY->PROMOTE/REJECT->INHERIT->SELECT_NEXT",
         "selection_before":sel0,"evidence":evidence,"decision":decision,"verification":verification,"applied":applied,"selection_after":sel1}
    out_path=ROOT/'crypton/reports/benchmark_v3/LIFECYCLE_DEMO.json'
    out_path.write_text(json.dumps(out,indent=2))
    save_registry(reg_path, reg)
    print(json.dumps({"decision":decision['decision'],"verifier_ok":verification['ok'],"applied":applied['applied'],"selected_after":sel1['selected']}, indent=2))
if __name__=='__main__':
    main()
