#!/usr/bin/env python3
"""Verifier B: independent second implementation (no import of verify_raw_records)."""
from __future__ import annotations
import json, sys
from pathlib import Path

def main():
    path=Path(sys.argv[1])
    rows=[json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    n=0; true_ok=0; oracle=0; fp=0; fail=0; errors=[]
    seen=set()
    for i,r in enumerate(rows):
        n+=1
        # identity/duplicate
        key=(r.get('generation'),r.get('system'),r.get('seed'),r.get('instance_index'),r.get('candidate_id'))
        if key in seen:
            errors.append({'i':i,'err':'duplicate record key','key':key})
        seen.add(key)
        tk = bool(r.get('true_key_success'))
        om = bool(r.get('oracle_match'))
        fpf = bool(r.get('false_positive'))
        fl = bool(r.get('failure'))
        pred=r.get('predicted_key'); actual=r.get('true_key')
        # recompute from fields
        tk2 = (pred == actual)
        om2 = bool(om) # oracle is observed; but check consistency
        fp2 = om and (not tk2)
        fl2 = (not om)
        if tk != tk2: errors.append({'i':i,'err':'true_key_success mismatch'})
        if fpf != fp2: errors.append({'i':i,'err':'false_positive mismatch'})
        if fl != fl2: errors.append({'i':i,'err':'failure mismatch'})
        if tk and not om: errors.append({'i':i,'err':'true_key implies oracle'})
        # required fields
        for f in ['experiment_id','generation','candidate_id','seed','instance_index','true_key','compute_budget']:
            if f not in r: errors.append({'i':i,'err':f'missing {f}'})
        true_ok += int(tk2); oracle += int(om); fp += int(fp2); fail += int(fl2)
    out={'n':n,'true_key_success_rate':true_ok/n if n else 0,'oracle_match_rate':oracle/n if n else 0,
         'false_positive_rate':fp/n if n else 0,'failure_rate':fail/n if n else 0,'errors':errors,'ok':len(errors)==0}
    print(json.dumps(out, indent=2))
    return 0 if out['ok'] else 1

if __name__=='__main__':
    raise SystemExit(main())
