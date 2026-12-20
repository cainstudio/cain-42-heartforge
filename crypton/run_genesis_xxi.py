#!/usr/bin/env python3
import json, random, hashlib, sys
from pathlib import Path
sys.path.insert(0,'.')
from crypton.tsp_domain import make_points, tour_length, is_valid_tour, exact_optimal, nearest_neighbor, random_tour
from crypton.tsp_dsl import make_prog, random_prog, mutate_prog, execute_prog, prog_hash
from crypton.raw_records import write_records

OUT=Path('crypton/reports/genesis_xxi'); OUT.mkdir(parents=True,exist_ok=True)
SEEDS=[1,2,3,4,5]
N=8

def eval_method(name, fn, seeds=SEEDS, n=N):
    records=[]
    for s in seeds:
        pts=make_points(n,s)
        opt=exact_optimal(pts)
        if name.startswith('dsl:'):
            rng=random.Random(f"tsp|{s}|{name}")
            tour=fn(pts,rng)
        else:
            tour=fn(pts, random.Random(f"tsp|{s}|{name}"))
        valid=is_valid_tour(tour,n)
        tl=tour_length(pts,tour) if valid else None
        gap=(tl/opt['length']-1.0) if valid else None
        records.append({"experiment_id":"GENESIS_XXI_TSP","domain":"tsp","seed":s,"n":n,"method":name,
            "instance_id":f"tsp_n{n}_s{s}","true_key":opt['length'],"predicted_key":tl,
            "true_key_success":bool(valid and abs(tl-opt['length'])<1e-9),"oracle_match":bool(valid),
            "false_positive":False,"failure":bool(not valid),
            "tour_length":tl,"optimal_length":opt['length'],"gap":gap,"compute_budget":n})
    return records

# baselines
baselines={
  'nearest_neighbor': lambda pts,rng: nearest_neighbor(pts,0),
  'random_tour': lambda pts,rng: random_tour(pts,rng),
}
# DSL candidates
cands=[
  make_prog('nearest','none','0',hypothesis='baseline nn'),
  make_prog('nearest','2step','0',hypothesis='nn+2step lookahead'),
  make_prog('nearest','2step','centroid',hypothesis='centroid start + 2step'),
  make_prog('nearest','none','centroid',hypothesis='centroid start'),
  make_prog('farthest','none','0',hypothesis='anti-heuristic'),
  make_prog('random','none','0',hypothesis='random pick'),
]
# also generate a few mutations
rng=random.Random(7)
for base in cands[:2]:
    cands.append(mutate_prog(rng,base,'mutation'))

all_records=[]; results=[]
for name,fn in baselines.items():
    recs=eval_method(name,fn); all_records+=recs
    gaps=[r['gap'] for r in recs if r['gap'] is not None]
    results.append({'method':name,'mean_gap':sum(gaps)/len(gaps),'optimal_hits':sum(1 for r in recs if r['true_key_success'])})
for prog in cands:
    name=f"dsl:{prog['id']}"
    fn=lambda pts,rng, p=prog: execute_prog(p,pts,rng)
    recs=eval_method(name,fn); all_records+=recs
    gaps=[r['gap'] for r in recs if r['gap'] is not None]
    results.append({'method':name,'prog':prog,'mean_gap':sum(gaps)/len(gaps),'optimal_hits':sum(1 for r in recs if r['true_key_success'])})

write_records(OUT/'raw_records.jsonl', all_records)
(OUT/'summary.json').write_text(json.dumps({'n':N,'seeds':SEEDS,'results':results,'note':'Toy TSP n=8. Authorized synthetic. Not a mathematical breakthrough claim.'}, indent=2))
print(json.dumps(sorted([(r['method'],round(r['mean_gap'],4),r['optimal_hits']) for r in results], key=lambda x:x[1])))
