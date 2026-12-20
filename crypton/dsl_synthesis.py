"""Constrained DSL for search/refine strategies (toy domain).

Primitives are composed into an executable program. Structural hash = identity.
Not open-ended AGI invention; limited operator DSL.
"""
from __future__ import annotations
import hashlib, json, random
from dataclasses import dataclass, asdict
from typing import Dict, Any, List, Callable

from crypton.benchmark_v2 import _ddt_ranked_deltas, score_key
from crypton.toy_ciphers import toy_spn_encrypt as _encrypt

OPS = {
  "seed_source": ["random","ddt_ranked"],
  "seed_frac": [0.01,0.02,0.05,0.1],
  "refine_top": [4,8,12,16],
  "refine_mode": ["local_xor_delta","none"],
}

def program_hash(prog: Dict[str,Any]) -> str:
    body={k:prog[k] for k in ["seed_source","seed_frac","refine_top","refine_mode"]}
    return hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()[:16]

def make_program(seed_source, seed_frac, refine_top, refine_mode, parent=None, hypothesis="") -> Dict[str,Any]:
    prog={"seed_source":seed_source,"seed_frac":seed_frac,"refine_top":refine_top,"refine_mode":refine_mode,
          "parent":parent,"hypothesis":hypothesis}
    prog["id"]="prog_"+program_hash(prog)
    prog["structural_hash"]=program_hash(prog)
    return prog

def random_program(rng: random.Random, parent=None, hypothesis="") -> Dict[str,Any]:
    return make_program(rng.choice(OPS['seed_source']), rng.choice(OPS['seed_frac']), rng.choice(OPS['refine_top']), rng.choice(OPS['refine_mode']), parent=parent, hypothesis=hypothesis)

def mutate_program(rng: random.Random, prog: Dict[str,Any], hypothesis="mutated") -> Dict[str,Any]:
    k=rng.choice(list(OPS.keys()))
    args={kk:prog[kk] for kk in OPS}
    args[k]=rng.choice(OPS[k])
    return make_program(**args, parent=prog['id'], hypothesis=hypothesis)

def execute_program(prog: Dict[str,Any], inst, budget: int, rng: random.Random, ranked: List[int]):
    tried=set(); guesses=0
    n_seeds=max(4,int(budget*prog['seed_frac']))
    if prog['seed_source']=='ddt_ranked':
        seeds=[]
        for dx in ranked[:8]:
            for hi in range(0,256): seeds.append(((hi<<8) ^ (dx*0x11)) & 0xFFFF)
        rng.shuffle(seeds); seeds=seeds[:n_seeds]
    else:
        seeds=[rng.randrange(0,1<<16) for _ in range(n_seeds)]
    scored=[]
    for k in seeds:
        k&=0xFFFF
        if k in tried or guesses>=budget: continue
        tried.add(k); guesses+=1
        if score_key(inst,k): return k,guesses,True
        ct=_encrypt(inst.plaintext,k,rounds=inst.rounds)
        scored.append((16-(ct^inst.ciphertext).bit_count(),k))
    scored.sort(reverse=True)
    if prog['refine_mode']=='local_xor_delta':
        for _s,k in scored[:prog['refine_top']]:
            for delta in range(1,budget-guesses+1):
                cand=(k^delta)&0xFFFF
                if cand in tried: continue
                tried.add(cand); guesses+=1
                if score_key(inst,cand): return cand,guesses,True
                if guesses>=budget: return None,guesses,False
            if guesses>=budget: break
    while guesses<budget:
        k=rng.randrange(0,1<<16)
        if k in tried: continue
        tried.add(k); guesses+=1
        if score_key(inst,k): return k,guesses,True
    return None,guesses,False

class ProgramArchive:
    def __init__(self):
        self.by_hash: Dict[str,Dict[str,Any]] = {}
    def has(self, prog): return prog['structural_hash'] in self.by_hash
    def add(self, prog):
        self.by_hash.setdefault(prog['structural_hash'], prog)
        return prog
    def __len__(self): return len(self.by_hash)

def generate_candidates(rng: random.Random, archive: ProgramArchive, n:int=6, evidence:Dict[str,Any]=None) -> List[Dict[str,Any]]:
    evidence=evidence or {}
    out=[]
    # evidence-driven seed: prefer refinement when helpful
    if evidence.get('refinement_helped', True):
        base=make_program('random',0.02,12,'local_xor_delta',hypothesis='refinement helps (evidence-driven)')
        if not archive.has(base): out.append(base)
    attempts=0
    while len(out)<n and attempts<200:
        attempts+=1
        if out and rng.random()<0.7:
            cand=mutate_program(rng, rng.choice(out), hypothesis='mutation')
        else:
            cand=random_program(rng, hypothesis='random')
        if not archive.has(cand) and not any(c['structural_hash']==cand['structural_hash'] for c in out):
            out.append(cand)
    for c in out: archive.add(c)
    return out
