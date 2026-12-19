#!/usr/bin/env python3
"""Verifier A: reconstruct metrics from raw per-instance records (no summary trust)."""
from __future__ import annotations
import json, sys, hashlib
from pathlib import Path
from typing import Dict, Any, List

def recompute(records: List[Dict[str,Any]]) -> Dict[str,Any]:
    n=len(records)
    true_ok=sum(1 for r in records if r['true_key_success'])
    oracle=sum(1 for r in records if r['oracle_match'])
    fp=sum(1 for r in records if r['false_positive'])
    fail=sum(1 for r in records if r['failure'])
    # consistency checks
    errors=[]
    for i,r in enumerate(records):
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
