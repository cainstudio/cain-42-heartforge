import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from crypton.promotion_engine import decide_promotion, apply_decision
from crypton.promotion_verifier import verify_decision
from crypton.experiment_selector import select_candidates

def base_strategy(status='EXPERIMENTAL'):
    return {"strategy_id":"S1","status":status}

def good_evidence():
    return {"manifest_verified":True,"tests_passed":True,"equal_compute":True,
            "primary_metric":0.30,"baseline_primary_metric":0.16,"seeds":5,"per_seed_direction":5,
            "min_improvement":0.10,"independent_verifier_ok":True,"metric_type":"TRUE_KEY_SUCCESS","ref":"r1"}

def criteria():
    return {"min_improvement":0.10,"min_seeds_direction":4,"min_total_seeds":5}

def test_qualifying_promoted():
    s=base_strategy(); e=good_evidence(); c=criteria()
    d=decide_promotion(strategy=s,evidence=e,criteria=c)
    assert d['decision']=='PROMOTE'
    v=verify_decision(strategy=s,evidence=e,criteria=c,decision=d)
    assert v['ok']
    reg={"strategies":[s]}
    res=apply_decision(reg,d,verifier_approved=v['ok'])
    assert res['applied'] and reg['strategies'][0]['status']=='PROMOTED'

def test_failed_rejected():
    s=base_strategy(); e=good_evidence(); e['primary_metric']=0.05; e['per_seed_direction']=1
    d=decide_promotion(strategy=s,evidence=e,criteria=criteria())
    assert d['decision']=='REJECT'
    v=verify_decision(strategy=s,evidence=e,criteria=criteria(),decision=d)
    assert v['ok']

def test_inconclusive_not_promoted():
    s=base_strategy(); e=good_evidence(); del e['tests_passed']  # missing evidence
    d=decide_promotion(strategy=s,evidence=e,criteria=criteria())
    assert d['decision']=='INCONCLUSIVE'

def test_missing_evidence_blocks_promotion():
    s=base_strategy(); e=good_evidence(); e['independent_verifier_ok']=False
    d=decide_promotion(strategy=s,evidence=e,criteria=criteria())
    assert d['decision']=='BLOCKED'

def test_tampered_evidence_blocks_promotion():
    s=base_strategy(); e=good_evidence(); c=criteria()
    d=decide_promotion(strategy=s,evidence=e,criteria=c)
    # tamper evidence after decision
    e2=dict(e); e2['primary_metric']=0.10  # no longer qualifies
    v=verify_decision(strategy=s,evidence=e2,criteria=c,decision=d)
    assert not v['ok']
    reg={"strategies":[s]}
    res=apply_decision(reg,d,verifier_approved=v['ok'])
    assert not res['applied']
    assert reg['strategies'][0]['status']=='EXPERIMENTAL'

def test_oracle_only_cannot_qualify():
    s=base_strategy(); e=good_evidence(); e['metric_type']='ORACLE_MATCH'
    d=decide_promotion(strategy=s,evidence=e,criteria=criteria())
    assert d['decision']=='BLOCKED'
    v=verify_decision(strategy=s,evidence=e,criteria=criteria(),decision=d)
    assert v['ok']  # verifier agrees it's blocked

def test_rejected_cannot_silently_reenter():
    s=base_strategy(status='REJECTED'); e=good_evidence()
    d=decide_promotion(strategy=s,evidence=e,criteria=criteria())
    assert d['decision']=='BLOCKED'

def test_selector_consumes_registry():
    reg={"strategies":[
        {"strategy_id":"A","status":"REJECTED"},
        {"strategy_id":"B","status":"PROMOTED"},
        {"strategy_id":"C","status":"EXPERIMENTAL"},
    ]}
    out=select_candidates(reg, ["A","B","C","D"], max_candidates=3)
    assert 'A' in out['excluded']
    assert out['selected'][0]=='B'
    assert 'A' not in out['selected']

if __name__=='__main__':
    test_qualifying_promoted(); test_failed_rejected(); test_inconclusive_not_promoted()
    test_missing_evidence_blocks_promotion(); test_tampered_evidence_blocks_promotion()
    test_oracle_only_cannot_qualify(); test_rejected_cannot_silently_reenter(); test_selector_consumes_registry()
    print('PASS')
