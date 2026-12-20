#!/usr/bin/env python3
"""Verifier A: reconstruct metrics from raw per-instance records (no summary trust)."""
from __future__ import annotations
import json, sys, hashlib
from pathlib import Path
from typing import Dict, Any, List

def recompute(records: List[Dict[str,Any]]) -> Dict[str,Any]:
    n=len(records)
    true_ok=0; oracle=0; fp=0; fail=0
    # consistency checks
    errors=[]
    seen=set()
    for i,r in enumerate(records):
        key=(r.get('generation'),r.get('system'),r.get('seed'),r.get('instance_index'),r.get('candidate_id'))
        if key in seen:
            errors.append({'i':i,'err':'duplicate record key','key':list(key)})
        seen.add(key)
        for f in ['experiment_id','generation','candidate_id','seed','instance_index','true_key','compute_budget']:
            if f not in r: errors.append({'i':i,'err':f'missing {f}'})
        tk=bool(r.get('true_key_success')); om=bool(r.get('oracle_match'))
        fpf=bool(r.get('false_positive')); fl=bool(r.get('failure'))
        true_ok+=int(tk); oracle+=int(om); fp+=int(fpf); fail+=int(fl)
        if r['true_key_success'] != (r['predicted_key']==r['true_key']):
            errors.append({'i':i,'err':'true_key_success mismatch'})
        if r['oracle_match'] and r['true_key_success'] and r['false_positive']:
            errors.append({'i':i,'err':'contradictory flags'})
        if (not r['oracle_match']) and r['true_key_success']:
            errors.append({'i':i,'err':'true_key implies oracle_match'})
        if r['false_positive'] != (r['oracle_match'] and not r['true_key_success']):
            errors.append({'i':i,'err':'false_positive mismatch'})
        if r['failure'] != (not r['oracle_match']):
            errors.append({'i':i,'err':'failure mismatch'})
    return {'n':n,'true_key_success_rate':true_ok/n if n else 0,'oracle_match_rate':oracle/n if n else 0,
            'false_positive_rate':fp/n if n else 0,'failure_rate':fail/n if n else 0,'errors':errors,'ok':len(errors)==0}

def main():
    path=Path(sys.argv[1])
    records=[json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    out=recompute(records)
    print(json.dumps(out, indent=2))
    return 0 if out['ok'] else 1

if __name__=='__main__':
    raise SystemExit(main())
