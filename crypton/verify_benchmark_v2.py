#!/usr/bin/env python3
"""Independent offline recalculation for benchmark_v2 result.json.

Does not import benchmark_v2.py logic; recomputes aggregates from raw per-instance records.
"""
from __future__ import annotations
import json, hashlib, math
from pathlib import Path

def ci95(values):
    n=len(values); mean=sum(values)/n if n else 0.0
    if n<=1: return {"mean":mean,"lo":mean,"hi":mean,"n":n}
    var=sum((x-mean)**2 for x in values)/(n-1); se=math.sqrt(var/n); t=2.262 if n<=10 else 1.96
    return {"mean":mean,"lo":mean-t*se,"hi":mean+t*se,"n":n}

def main():
    root = Path('crypton/reports/benchmark_v2')
    result = json.loads((root/'result.json').read_text())
    manifest = json.loads((root/'manifest_sha256.json').read_text())
    files = manifest.get('files', manifest)  # support nested or flat
    # manifest check
    bad=[]; missing=[]
    for rel, expected in files.items():
        if not isinstance(expected, str): continue
        pth=root/rel
        if not pth.exists(): missing.append(rel); continue
        got=hashlib.sha256(pth.read_bytes()).hexdigest()
        if got!=expected: bad.append(rel)
    # recalc
    mismatches=[]
    for m, agg in result['aggregate_final_test'].items():
        vals=[]
        for run in result['runs']:
            per = run['results']['final_test'][m]['per_instance']
            vals.append(sum(1 for x in per if x['ok'])/len(per))
        if vals != agg['per_seed_success_rate']:
            mismatches.append({'method':m,'recalc':vals,'reported':agg['per_seed_success_rate']})
        # ci
        rec = ci95(vals)
        # compare means
        if abs(rec['mean'] - agg['success_ci95_over_seeds']['mean']) > 1e-9:
            mismatches.append({'method':m,'kind':'ci_mean_mismatch','recalc':rec,'reported':agg['success_ci95_over_seeds']})
    out = {
        "manifest_ok": len(bad)==0 and len(missing)==0,
        "manifest_bad": bad,
        "manifest_missing": missing,
        "recalc_mismatches": mismatches,
        "status": "PASS" if (len(bad)==0 and len(missing)==0 and len(mismatches)==0) else "FAIL"
    }
    print(json.dumps(out, indent=2))
    return 0 if out['status']=='PASS' else 1

if __name__=='__main__':
    raise SystemExit(main())
