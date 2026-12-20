#!/usr/bin/env python3
import json, sys
from pathlib import Path
import sys,os
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from evolution_viii.manifest import sha256_file
out=Path(sys.argv[sys.argv.index('--dir')+1]) if '--dir' in sys.argv else Path('reports/rsi_policy_ablation_v1')
raw=json.loads((out/'raw_records.json').read_text())['records']
summary=json.loads((out/'summary.json').read_text())
errors=[]; checks=[]
# manifest
m=json.loads((out/'manifest_sha256.json').read_text())
for rel,eh in m.items():
    p=out/rel
    if not p.exists() or sha256_file(p)!=eh: errors.append(f'manifest:{rel}')
checks.append({'check':'manifest','ok':len(errors)==0})
# recompute per generation
from collections import defaultdict
overall=defaultdict(list)
for r in raw: overall[r['generation']].append(r)
recomputed={}
for gen,rows in overall.items():
    n=len(rows)
    recomputed[gen]={'n':n,'true_key_success_rate':sum(1 for x in rows if x['true_key_recovered'])/n,
                     'oracle_success_rate':sum(1 for x in rows if x['ok'])/n,
                     'false_positive_rate':sum(1 for x in rows if x['false_positive'])/n,
                     'guesses_mean':sum(x['guesses'] for x in rows)/n}
# compare to summary aggregates
# summary.decision uses means over seeds; recompute means over seeds
by_seed=defaultdict(list)
for r in raw: by_seed[(r['seed'],r['generation'])].append(r)
per_seed=defaultdict(list)
for (seed,gen),rows in by_seed.items():
    n=len(rows); per_seed[gen].append(sum(1 for x in rows if x['true_key_recovered'])/n)
for gen,vals in per_seed.items():
    mean=sum(vals)/len(vals)
    reported=summary['summary_true_key'][gen]['mean']
    if abs(mean-reported)>1e-9: errors.append(f'summary_mismatch:{gen}:{mean}!={reported}')
checks.append({'check':'recompute_matches_summary','ok':not any('summary_mismatch' in e for e in errors),'recomputed_means':{g:sum(v)/len(v) for g,v in per_seed.items()}})
# auth
dec=json.loads((out/'authorization_decision.json').read_text())
if dec.get('decision')!='ALLOW': errors.append('auth not allow')
checks.append({'check':'authorization','ok':dec.get('decision')=='ALLOW'})
res={'ok':len(errors)==0,'errors':errors,'checks':checks,'records':len(raw)}
print(json.dumps(res,indent=2))
sys.exit(0 if res['ok'] else 1)
