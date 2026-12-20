from __future__ import annotations
import argparse,json,sys,time,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from cain42.governance import load_authorization, require_authorization, write_decision
from evolution_viii.manifest import build_manifest, write_json
from crypton.benchmark_v2 import make_split, _ddt_ranked_deltas, heuristic_beam_ddt

def eval_rows(instances,budget,ranked_deltas,seed,tag,gen,policy_name):
    rows=[]
    for i,inst in enumerate(instances):
        rng=random.Random(f"{tag}|{seed}|{gen}|{policy_name}|{i}")
        res=heuristic_beam_ddt(inst,budget,rng,ranked_deltas)
        rows.append({'generation':gen,'seed':seed,'policy':policy_name,'instance_index':i,'plaintext':inst.plaintext,'ciphertext':inst.ciphertext,'true_key':inst.key,
                     'ok':bool(res['ok']),'guesses':int(res['guesses']),'found_key':res.get('found_key'),'false_positive':bool(res.get('false_positive',False)),
                     'true_key_recovered':bool(res['ok'] and res.get('found_key')==inst.key)})
    return rows

def summarize(rows):
    n=len(rows)
    return {'n':n,'true_key_success_rate':sum(1 for r in rows if r['true_key_recovered'])/n,'oracle_success_rate':sum(1 for r in rows if r['ok'])/n,'false_positive_rate':sum(1 for r in rows if r['false_positive'])/n,'guesses_mean':sum(r['guesses'] for r in rows)/n}

def policy_candidates(base):
    n=len(base)
    cands=[('frozen_base', base), ('reversed', list(reversed(base))), ('stride2', base[::2]+base[1::2]), ('stride3', base[::3]+base[1::3]+base[2::3]), ('tail_first', base[n//2:]+base[:n//2])]
    # dedupe
    seen=set(); out=[]
    for name,pol in cands:
        k=tuple(pol)
        if k in seen: continue
        seen.add(k); out.append((name,pol))
    return out

def select_policy(train_instances, budget, base, seed):
    cands=policy_candidates(base)
    best_name, best_pol = cands[0]
    best_score=-1
    details=[]
    for name,pol in cands:
        rows=eval_rows(train_instances,budget,pol,seed,'select','G1_select',name)
        s=summarize(rows)
        details.append({'policy':name,'train_true_key':s['true_key_success_rate'],'train_oracle':s['oracle_success_rate']})
        score=s['true_key_success_rate']
        if score>best_score or (score==best_score and name=='frozen_base'):
            best_score=score; best_name=name; best_pol=pol
    return best_name,best_pol,details

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--auth',required=True); ap.add_argument('--out',default='reports/rsi_policy_selection_v2')
    args=ap.parse_args(); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    auth=load_authorization(args.auth); decision=require_authorization(auth,scope='crypton.toy_spn.benchmark',target='toy_spn_16bit',requested_budget=2048)
    write_decision(out/'authorization_decision.json',decision)
    seeds=[20261220,20261221,20261222,20261223,20261224]; budget=2048; select_budget=512
    all_rows=[]; runs=[]
    for seed in seeds:
        split=make_split(seed=seed,n_train=8,n_val=6,n_final=20,rounds=2)
        base=_ddt_ranked_deltas(split['train'])
        # selection on train only
        sel_name,sel_pol,details=select_policy(split['train'],select_budget,base,seed)
        # Gen1 holdout
        g0=eval_rows(split['final_test'],budget,base,seed,'holdout','G0_frozen','frozen_base')
        g1=eval_rows(split['final_test'],budget,sel_pol,seed,'holdout','G1_selected',sel_name)
        # random control
        cands=policy_candidates(base)
        rnd=cands[random.Random(f"rnd|{seed}").randrange(len(cands))]
        gr=eval_rows(split['final_test'],budget,rnd[1],seed,'holdout','G1_random_control',rnd[0])
        # Gen2 inheritance on new seed block
        seed2=seed+1000; split2=make_split(seed=seed2,n_train=8,n_val=6,n_final=20,rounds=2)
        base2=_ddt_ranked_deltas(split2['train'])
        sel2_name,sel2_pol,_=select_policy(split2['train'],select_budget,base2,seed2)
        g2_frozen=eval_rows(split2['final_test'],budget,base2,seed2,'holdout','G2_frozen','frozen_base')
        g2_inherited=eval_rows(split2['final_test'],budget,sel_pol,seed2,'holdout','G2_inherited_selected',sel_name)
        g2_reselected=eval_rows(split2['final_test'],budget,sel2_pol,seed2,'holdout','G2_reselected',sel2_name)
        g2_random_cand=cands[random.Random(f"rnd2|{seed2}").randrange(len(cands))]
        g2_random=eval_rows(split2['final_test'],budget,g2_random_cand[1],seed2,'holdout','G2_random_control',g2_random_cand[0])
        rows=g0+g1+gr+g2_frozen+g2_inherited+g2_reselected+g2_random
        all_rows.extend(rows)
        runs.append({'seed':seed,'seed2':seed2,'selected_policy':sel_name,'selection_details':details,'g2_reselected_policy':sel2_name,
                     'summaries':{k:summarize(v) for k,v in [('G0_frozen',g0),('G1_selected',g1),('G1_random_control',gr),('G2_frozen',g2_frozen),('G2_inherited_selected',g2_inherited),('G2_reselected',g2_reselected),('G2_random_control',g2_random)]}})
    def agg(gen):
        vals=[r['summaries'][gen]['true_key_success_rate'] for r in runs]; return {'mean':sum(vals)/len(vals),'per_seed':vals}
    summary={g:agg(g) for g in ['G0_frozen','G1_selected','G1_random_control','G2_frozen','G2_inherited_selected','G2_reselected','G2_random_control']}
    a=summary['G0_frozen']['mean']; b=summary['G1_selected']['mean']
    wins=sum(1 for r in runs if r['summaries']['G1_selected']['true_key_success_rate']>=r['summaries']['G0_frozen']['true_key_success_rate'])
    strict=sum(1 for r in runs if r['summaries']['G1_selected']['true_key_success_rate']>r['summaries']['G0_frozen']['true_key_success_rate'])
    supported=(b>=a+0.10 and wins>=4)
    verdict='SUPPORTED_BOUNDED' if supported else 'NULL_NOT_SUPPORTED'
    report={'experiment':'RSI_POLICY_SELECTION_V2','timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
            'predeclared':{'seeds':seeds,'budget':budget,'select_budget':select_budget,'decision_rule':'B>=A+0.10 mean and B>=A on >=4/5 seeds'},
            'summary_true_key':summary,'decision':{'A_frozen_mean':a,'B_selected_mean':b,'delta':b-a,'seeds_B_ge_A':wins,'seeds_B_gt_A':strict,'supported':supported,'verdict':verdict},
            'runs':runs,'execution':{'status':'EXECUTED','authorization_digest':decision['auth_digest']},
            'honesty':'Toy synthetic only. Policy selection over small fixed set. Not proof of RSI/AGI. Independent external replication: NONE.'}
    write_json(out/'raw_records.json',{'records':all_rows}); write_json(out/'summary.json',report)
    write_json(out/'manifest_sha256.json',build_manifest(out))
    print(json.dumps({'verdict':verdict,'delta':b-a,'g2_inh_delta':summary['G2_inherited_selected']['mean']-summary['G2_frozen']['mean']},indent=2))

if __name__=='__main__': main()
