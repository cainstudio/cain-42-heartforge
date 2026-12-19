"""Tiny pure-Python DPLL SAT solver (educational, CPU-feasible).

Used for authorized toy-cipher constraint demos only.
Not optimized; intended for small CNF instances.
"""
from __future__ import annotations
from typing import List, Optional, Dict

Clause = List[int]  # literals: positive int var or negative
Formula = List[Clause]

def simplify(formula: Formula, lit: int) -> Optional[Formula]:
    new = []
    for c in formula:
        if lit in c:
            continue  # satisfied
        if -lit in c:
            nc = [x for x in c if x != -lit]
            if not nc:
                return None  # conflict
            new.append(nc)
        else:
            new.append(c)
    return new

def unit_propagate(formula: Formula, assign: Dict[int,bool]) -> Optional[Formula]:
    changed = True
    while changed:
        changed = False
        unit = None
        for c in formula:
            if len(c) == 1:
                unit = c[0]
                break
            if len(c) == 0:
                return None
        if unit is None:
            return formula
        var = abs(unit)
        val = unit > 0
        if var in assign:
            if assign[var] != val:
                return None
            # already assigned consistently; remove clause by simplification
        assign[var] = val
        formula = simplify(formula, unit)
        if formula is None:
            return None
        changed = True
    return formula

def choose_var(formula: Formula, assign: Dict[int,bool]) -> Optional[int]:
    # smallest variable heuristic
    for c in formula:
        for lit in c:
            v = abs(lit)
            if v not in assign:
                return v
    return None

def dpll(formula: Formula, assign: Dict[int,bool]) -> Optional[Dict[int,bool]]:
    formula = unit_propagate(formula, assign)
    if formula is None:
        return None
    if not formula:
        return assign
    var = choose_var(formula, assign)
    if var is None:
        return assign
    for val in (True, False):
        a2 = dict(assign)
        a2[var] = val
        lit = var if val else -var
        f2 = simplify(formula, lit)
        if f2 is None:
            continue
        res = dpll(f2, a2)
        if res is not None:
            return res
    return None

def solve(formula: Formula, n_vars: int = None) -> Optional[Dict[int,bool]]:
    return dpll([list(c) for c in formula], {})
