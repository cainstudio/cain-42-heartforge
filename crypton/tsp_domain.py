"""Small TSP domain (authorized synthetic). Exact optimal by brute force for n<=9."""
from __future__ import annotations
import random, itertools, math
from typing import List, Tuple, Dict, Any

def make_points(n:int, seed:int):
    rnd=random.Random(seed)
    return [(rnd.random(), rnd.random()) for _ in range(n)]

def dist(a,b): return math.hypot(a[0]-b[0], a[1]-b[1])

def tour_length(points, tour):
    return sum(dist(points[tour[i]], points[tour[(i+1)%len(tour)]]) for i in range(len(tour)))

def is_valid_tour(tour, n):
    return sorted(tour)==list(range(n)) and len(tour)==n

def exact_optimal(points):
    n=len(points); best=None; best_t=None
    for perm in itertools.permutations(range(1,n)):
        tour=[0]+list(perm)
        l=tour_length(points,tour)
        if best is None or l<best: best=l; best_t=tour
    return {'tour':best_t,'length':best}

def nearest_neighbor(points, start=0):
    n=len(points); used=[False]*n; tour=[start]; used[start]=True; cur=start
    for _ in range(n-1):
        nxt=min([j for j in range(n) if not used[j]], key=lambda j: dist(points[cur],points[j]))
        tour.append(nxt); used[nxt]=True; cur=nxt
    return tour

def random_tour(points, rng:random.Random):
    t=list(range(len(points))); rng.shuffle(t); return t
