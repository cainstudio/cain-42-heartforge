"""Constrained DSL for TSP next-city selection."""
from __future__ import annotations
import hashlib, json, random
from typing import Dict, Any, List
from crypton.tsp_domain import dist, tour_length, is_valid_tour

OPS={
 'pick':['nearest','farthest','random'],
 'lookahead':['none','2step'],
 'start':['0','centroid'],
}

def prog_hash(prog): 
    body={k:prog[k] for k in OPS}; return hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()[:16]

def make_prog(pick,lookahead,start,parent=None,hypothesis=""):
    prog={'pick':pick,'lookahead':lookahead,'start':start,'parent':parent,'hypothesis':hypothesis}
    prog['id']='tsp_'+prog_hash(prog); prog['structural_hash']=prog_hash(prog); return prog

def random_prog(rng,parent=None,hypothesis='random'):
    return make_prog(rng.choice(OPS['pick']),rng.choice(OPS['lookahead']),rng.choice(OPS['start']),parent,hypothesis)

def mutate_prog(rng,prog,hypothesis='mutate'):
    k=rng.choice(list(OPS.keys())); args={kk:prog[kk] for kk in OPS}; args[k]=rng.choice(OPS[k])
    return make_prog(**args,parent=prog['id'],hypothesis=hypothesis)

def execute_prog(prog, points, rng:random.Random):
    n=len(points)
    if prog['start']=='centroid':
        cx=sum(p[0] for p in points)/n; cy=sum(p[1] for p in points)/n
        start=min(range(n), key=lambda i: (points[i][0]-cx)**2+(points[i][1]-cy)**2)
    else: start=0
    used=[False]*n; tour=[start]; used[start]=True; cur=start
    for _ in range(n-1):
        cand=[j for j in range(n) if not used[j]]
        if prog['pick']=='random':
            nxt=rng.choice(cand)
        elif prog['pick']=='farthest':
            # anti-heuristic (bad) included to test selection
            key=lambda j: -dist(points[cur],points[j])
            if prog['lookahead']=='2step':
                key=lambda j: -(dist(points[cur],points[j]) - min(dist(points[j],points[k]) for k in cand if k!=j))
            nxt=min(cand, key=key)
        else: # nearest
            key=lambda j: dist(points[cur],points[j])
            if prog['lookahead']=='2step':
                key=lambda j: dist(points[cur],points[j]) + 0.3*min((dist(points[j],points[k]) for k in cand if k!=j), default=0)
            nxt=min(cand, key=key)
        tour.append(nxt); used[nxt]=True; cur=nxt
    return tour
