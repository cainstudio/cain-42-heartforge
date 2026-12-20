"""Independent offline verifier for CRYPTON benchmark_v2 artifacts.

Recalculates aggregate metrics from per-instance records (does not import benchmark logic).
Verifies manifest SHA-256 hashes.
"""
from __future__ import annotations
import json, hashlib, math
from pathlib import Path

def _ci95(values):
    n=len(values)
    if n==0: return {"mean":0.0,"lo":0.0,"hi":0.0,"n":0}
    mean=sum(values)/n
    if n==1: return {"mean":mean,"lo":mean,"hi":mean,"n":1}
    var=sum((x-mean)**2 for x in values)/(n-1)
    se=math.sqrt(var/n)
    t=2.262 if n<=10 else 1.96
    return {"mean":mean,"lo":mean-t*se,"hi":mean+t*se,"n":n}

def verify(report_path: str, manifest_path: str) -> dict:
    report_p=Path(report_path)
    manifest_p=Path(manifest_path)
    report=json.loads(report_p.read_text())
    manifest=json.loads(manifest_p.read_text())
    files=manifest.get('files',manifest)
    # hash check
    hash_ok=True
    hash_details={}
    for name,expected in files.items():
        if name=='file_count': continue
        p=manifest_p.parent/name
        if not p.exists():
            hash_ok=False; hash_details[name]='MISSING'; continue
        got=hashlib.sha256(p.read_bytes()).hexdigest()
        hash_details[name]='OK' if got==expected else 'MISMATCH'
        if got!=expected: hash_ok=False
    # recalc
    recalc={}
    runs=report.get('runs',[])
    methods=None
    for run in runs:
        ft=run['results']['final_test']
        if methods is None: methods=list(ft.keys())
        for m in methods:
            recs=ft[m]['per_instance']
            succ=[1.0 if r['ok'] else 0.0 for r in recs]
            guesses=[float(r['guesses']) for r in recs]
            fp=[1.0 if r.get('false_positive') else 0.0 for r in recs]
            recalc.setdefault(m,{'per_seed_success':[],'per_seed_guesses':[],'per_seed_fp':[]})
            recalc[m]['per_seed_success'].append(sum(succ)/len(succ))
            recalc[m]['per_seed_guesses'].append(sum(guesses)/len(guesses))
            recalc[m]['per_seed_fp'].append(sum(fp)/len(fp))
            # check reported per-run values
    mismatches=[]
    agg=report.get('aggregate_final_test',{})
    for m,v in recalc.items():
        reported=agg.get(m,{})
        mean=sum(v['per_seed_success'])/len(v['per_seed_success'])
        if abs(mean - reported.get('final_test_success_rate_mean_over_seeds',-999))>1e-9:
            mismatches.append(f"{m}:mean")
        if v['per_seed_success'] != reported.get('per_seed_success_rate'):
            # allow float formatting
            if len(v['per_seed_success'])!=len(reported.get('per_seed_success_rate',[])) or any(abs(a-b)>1e-9 for a,b in zip(v['per_seed_success'],reported.get('per_seed_success_rate',[]))):
                mismatches.append(f"{m}:per_seed")
        # ci check
        ci=_ci95(v['per_seed_success'])
        rep_ci=reported.get('success_ci95_over_seeds',{})
        for k in ['mean','lo','hi','n']:
            if abs(ci[k]-rep_ci.get(k,-999))>1e-6:
                mismatches.append(f"{m}:ci:{k}")
    return {
        "hash_ok": hash_ok,
        "hash_details": hash_details,
        "recalc_matches_reported": len(mismatches)==0,
        "mismatches": mismatches,
        "recalculated": {m:{"mean":sum(v['per_seed_success'])/len(v['per_seed_success']),"per_seed":v['per_seed_success'],"ci95":_ci95(v['per_seed_success'])} for m,v in recalc.items()},
    }

if __name__=='__main__':
    base=Path(__file__).resolve().parents[1]/'crypton/reports/benchmark_v2'
    out=verify(str(base/'result.json'), str(base/'manifest_sha256.json'))
    print(json.dumps(out, indent=2))
    raise SystemExit(0 if (out['hash_ok'] and out['recalc_matches_reported']) else 1)
