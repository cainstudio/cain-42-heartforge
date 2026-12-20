"""Preregristered bounded RSI policy-ablation experiment (toy SPN only).

Primary question (second-order proxy): does a feedback-derived policy adaptation
improve sealed-holdout true-key recovery under equal budget, and does inherited
adapted policy remain beneficial in a subsequent generation?

NOT a proof of AGI/RSI. Toy synthetic domain only.
"""
from __future__ import annotations
import argparse, json, os, platform, random, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from cain42.governance import load_authorization, require_authorization, write_decision
from evolution_viii.manifest import build_manifest, write_json
from crypton.benchmark_v2 import make_split, score_key, _ddt_ranked_deltas, _encrypt, heuristic_beam_ddt

# --- policy machinery ---

def eval_policy_on_split(instances, budget, ranked_deltas, rng_factory, method_name):
    rows=[]
    for i,inst in enumerate(instances):
        rng=rng_factory(i)
        # use beam_ddt but with provided ranked_deltas ordering (policy)
        res=heuristic_beam_ddt(inst,budget,rng,ranked_deltas)
        rows.append({
            'instance_index':i,'plaintext':inst.plaintext,'ciphertext':inst.ciphertext,'true_key':inst.key,
            'ok':bool(res['ok']),'guesses':int(res['guesses']),'found_key':res.get('found_key'),
            'false_positive':bool(res.get('false_positive',False)),
            'true_key_recovered':bool(res['ok'] and res.get('found_key')==inst.key),
            'method':method_name
        })
    return rows


def learn_policy_from_feedback(train_instances, budget, base_ranked_deltas, seed):
    """Improver step: evaluate base policy on train instances, score delta buckets by success contribution.
    Returns adapted delta ordering. Uses ONLY train instances (no holdout)."""
    # score each delta by how often candidates derived from it appear in successful beam region
    scores={d:0.0 for d in base_ranked_deltas}
    rng=random.Random(f"learn|{seed}")
    for i,inst in enumerate(train_instances):
        # try each delta bucket cheaply: test representative candidate
        for d in base_ranked_deltas:
            k=((d*0x11) ^ (0<<8) ^ inst.ciphertext) & 0xFFFF
            # cheap probe: is this close?
            ct=_encrypt(inst.plaintext,k,rounds=inst.rounds)
            ham=bin(ct ^ inst.ciphertext).count('1')
            scores[d] += (16-ham) / 16.0
        # also reward deltas consistent with actual key (training feedback - allowed; uses train only)
        # This is "failure/feedback-derived" from train outcomes.
        # derive which delta bucket would generate true key neighborhood
        true=inst.key
        for d in base_ranked_deltas:
            base=((d*0x11) ^ inst.ciphertext) & 0xFFFF
            dist=bin((base ^ true) & 0xFFFF).count('1')
            scores[d] += max(0, (16-dist)) / 16.0
    adapted=sorted(base_ranked_deltas, key=lambda d:(-scores[d], d))
    return adapted, scores


def random_policy(base_ranked_deltas, seed):
    r=random.Random(f"random_policy|{seed}")
    d=list(base_ranked_deltas); r.shuffle(d); return d


def summarize(rows):
    n=len(rows)
    return {
        'n':n,
        'oracle_success_rate': sum(1 for r in rows if r['ok'])/n,
        'true_key_success_rate': sum(1 for r in rows if r['true_key_recovered'])/n,
        'false_positive_rate': sum(1 for r in rows if r['false_positive'])/n,
        'guesses_mean': sum(r['guesses'] for r in rows)/n,
    }


def run_generation(gen_name, seed, budget, policy_deltas, policy_source, split):
    # evaluate on holdout only
    rows=eval_policy_on_split(split['final_test'], budget, policy_deltas, lambda i: random.Random(f"{gen_name}|{seed}|{policy_source}|final|{i}"), policy_source)
    return {'generation':gen_name,'seed':seed,'budget':budget,'policy_source':policy_source,'policy_deltas':policy_deltas,'holdout_summary':summarize(rows),'holdout_rows':rows}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--auth', required=True)
    ap.add_argument('--out', default='reports/rsi_policy_ablation_v1')
    args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True, exist_ok=True)
    auth=load_authorization(args.auth)
    decision=require_authorization(auth, scope='crypton.toy_spn.benchmark', target='toy_spn_16bit', requested_budget=2048)
    write_decision(out/'authorization_decision.json', decision)

    seeds=[20261220,20261221,20261222,20261223,20261224]
    budget=2048
    prereg={'seeds':seeds,'budget':budget,'primary_outcome':'true_key_success_rate on sealed final_test','decision_rule':'B >= A + 0.10 mean and B>=A on >=4/5 seeds'}
    write_json(out/'preregistration_snapshot.json', prereg)

    all_runs=[]; all_rows=[]
    for seed in seeds:
        split=make_split(seed=seed, n_train=8, n_val=6, n_final=20, rounds=2)
        base=_ddt_ranked_deltas(split['train'])
        # Gen0: frozen baseline
        g0=run_generation('G0_frozen', seed, budget, base, 'frozen_beam_ddt', split)
        # Gen1: improver learns policy from train feedback only
        adapted, scores = learn_policy_from_feedback(split['train'], budget, base, seed)
        g1=run_generation('G1_adapted', seed, budget, adapted, 'adapted_policy_beam', split)
        # Control: random policy
        rnd=random_policy(base, seed)
        gc=run_generation('G1_random_control', seed, budget, rnd, 'random_policy_reorder', split)
        # Gen2: inherit Gen1 adapted policy (no relearning) and test on next-generation seed block (new split/holdout)
        seed2 = seed + 1000
        split2=make_split(seed=seed2, n_train=8, n_val=6, n_final=20, rounds=2)
        # frozen on gen2
        base2=_ddt_ranked_deltas(split2['train'])
        g2_frozen=run_generation('G2_frozen_newholdout', seed2, budget, base2, 'frozen_beam_ddt', split2)
        g2_inherited=run_generation('G2_inherited_policy', seed2, budget, adapted, 'inherited_gen1_policy', split2)
        g2_relearned, _=learn_policy_from_feedback(split2['train'], budget, base2, seed2)
        g2_relearned_run=run_generation('G2_relearned_policy', seed2, budget, g2_relearned, 'relearned_policy_beam', split2)
        g2_random=run_generation('G2_random_control', seed2, budget, random_policy(base2, seed2), 'random_policy_reorder', split2)
        run={'seed':seed,'seed2':seed2,'base_policy':base,'adapted_policy':adapted,'policy_changed':adapted!=base,
             'generations':{x['generation']:{'policy_source':x['policy_source'],'holdout_summary':x['holdout_summary'],'policy_deltas':x['policy_deltas']} for x in [g0,g1,gc,g2_frozen,g2_inherited,g2_relearned_run,g2_random]}}
        all_runs.append(run)
        for g in [g0,g1,gc,g2_frozen,g2_inherited,g2_relearned_run,g2_random]:
            for row in g['holdout_rows']:
                row={**row,'seed':g['seed'],'generation':g['generation'],'policy_source':g['policy_source']}
                all_rows.append(row)

    def agg(gen_name, field='true_key_success_rate'):
        vals=[r['generations'][gen_name]['holdout_summary'][field] for r in all_runs]
        return {'mean':sum(vals)/len(vals),'per_seed':vals}
    summary={
        'G0_frozen':agg('G0_frozen'),
        'G1_adapted':agg('G1_adapted'),
        'G1_random_control':agg('G1_random_control'),
        'G2_frozen_newholdout':agg('G2_frozen_newholdout'),
        'G2_inherited_policy':agg('G2_inherited_policy'),
        'G2_relearned_policy':agg('G2_relearned_policy'),
        'G2_random_control':agg('G2_random_control'),
    }
    # decision
    a=summary['G0_frozen']['mean']; b=summary['G1_adapted']['mean']
    wins=sum(1 for r in all_runs if r['generations']['G1_adapted']['holdout_summary']['true_key_success_rate'] >= r['generations']['G0_frozen']['holdout_summary']['true_key_success_rate'])
    strict_wins=sum(1 for r in all_runs if r['generations']['G1_adapted']['holdout_summary']['true_key_success_rate'] > r['generations']['G0_frozen']['holdout_summary']['true_key_success_rate'])
    supported = (b >= a + 0.10) and (wins >= 4)
    # second-order/inheritance checks
    g2_inh=summary['G2_inherited_policy']['mean']; g2_froz=summary['G2_frozen_newholdout']['mean']
    inheritance_helped = g2_inh > g2_froz
    verdict='SUPPORTED_BOUNDED' if supported else 'NULL_NOT_SUPPORTED'
    report={'experiment':'RSI_POLICY_ABLATION_V1','timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
            'predeclared':prereg,'summary_true_key':summary,'decision':{'A_frozen_mean':a,'B_adapted_mean':b,'delta_B_minus_A':b-a,'seeds_B_ge_A':wins,'seeds_B_gt_A':strict_wins,'supported':supported,'verdict':verdict},
            'inheritance_observation':{'G2_inherited_mean':g2_inh,'G2_frozen_mean':g2_froz,'delta':g2_inh-g2_froz,'inheritance_helped_on_mean':inheritance_helped,'note':'observational only; not a full higher-order RSI proof'},
            'runs':all_runs,'execution':{'status':'EXECUTED','authorization_digest':decision['auth_digest']},
            'honesty':'Toy synthetic domain only. Proxy for improver-policy adaptation, not proof of AGI/RSI. Small sample.'}
    write_json(out/'raw_records.json', {'records':all_rows})
    write_json(out/'summary.json', report)
    manifest=build_manifest(out)
    write_json(out/'manifest_sha256.json', manifest)
    print(json.dumps({'verdict':verdict,'delta':b-a,'g2_inheritance_delta':g2_inh-g2_froz}, indent=2))

if __name__=='__main__':
    main()
