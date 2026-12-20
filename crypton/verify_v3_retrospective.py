#!/usr/bin/env python3
"""Independently reconstruct V3 strict true-key metrics from deterministic instances.

Does NOT trust aggregate numbers in STRICT_TRUE_KEY_RETROSPECTIVE.json.
Recomputes from raw per-instance records + deterministic generator.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from crypton.benchmark_v3 import make_split_v3
from crypton.toy_ciphers import toy_spn_encrypt as enc

def main():
    r=json.loads((ROOT/'crypton/reports/benchmark_v3/result.json').read_text())
    out={"ok":True,"mismatches":[], "by_method":{}}
    for run in r['runs']:
        seed=run['seed']; sp=run['splits']
        split=make_split_v3(seed=seed, n_train=sp['train'], n_val=sp['validation'], n_final=sp['final_test'], rounds=run['rounds'])
        for mname, mres in run['results']['final_test'].items():
            d=out['by_method'].setdefault(mname, {'true_key_success':0,'oracle_match':0,'false_positive':0,'failure':0,'n':0})
            for inst, rec in zip(split['final_test'], mres['per_instance']):
                actual=inst.key; fk=rec['found_key']
                oracle = (fk is not None and enc(inst.plaintext,fk,rounds=inst.rounds)==inst.ciphertext)
                true_ok = (fk is not None and fk == actual)
                fp = oracle and not true_ok
                failure = not oracle
                # verify recorded flag consistency
                if oracle and rec.get('false_positive') != fp:
                    out['mismatches'].append({"seed":seed,"method":mname,"found":fk,"actual":actual})
                    out['ok']=False
                d['n']+=1; d['true_key_success']+=int(true_ok); d['oracle_match']+=int(oracle); d['false_positive']+=int(fp); d['failure']+=int(failure)
    for m,d in out['by_method'].items():
        n=d['n']
        d['true_key_success_rate']=d['true_key_success']/n
        d['oracle_match_rate']=d['oracle_match']/n
        d['false_positive_rate']=d['false_positive']/n
        d['failure_rate']=d['failure']/n
    print(json.dumps(out, indent=2))
    return 0 if out['ok'] else 1

if __name__=='__main__':
    raise SystemExit(main())
