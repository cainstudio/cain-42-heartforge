"""Adaptive knowledge engine (small, evidence-driven)."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Dict, Any, List, Optional
import hashlib, json

STATES = {"PROPOSED","VERIFIED","INHERITED","SUSPENDED","REJECTED"}
DECISIONS = {"INHERIT","MODIFY","EXPLORE_WITHOUT_INHERITANCE","REJECT_OR_SUSPEND"}

@dataclass
class KnowledgeItem:
    id: str
    state: str
    origin_experiment: str
    candidate_id: str
    config_hash: str
    evidence: Dict[str,Any]
    measured_performance: float
    compute_cost: int
    limitations: str
    applicable_domains: List[str]
    reason: str

    def to_dict(self): return asdict(self)

def make_item(*, origin_experiment, candidate_id, config_hash, evidence, measured_performance, compute_cost, limitations="", domains=None, reason=""):
    kid = hashlib.sha256(f"{origin_experiment}|{candidate_id}|{config_hash}".encode()).hexdigest()[:16]
    return KnowledgeItem(kid,'PROPOSED',origin_experiment,candidate_id,config_hash,evidence,measured_performance,compute_cost,limitations,domains or ['toy_spn'],reason)

def decide(item: KnowledgeItem, *, baseline_val: float, margin: float=0.0) -> str:
    """Return decision. Simple validation-evidence rule."""
    if item.state == 'REJECTED':
        return 'REJECT_OR_SUSPEND'
    if item.measured_performance is None:
        return 'EXPLORE_WITHOUT_INHERITANCE'
    if item.measured_performance > baseline_val + margin:
        return 'INHERIT'
    if item.measured_performance >= baseline_val:
        return 'MODIFY'  # borderline
    return 'EXPLORE_WITHOUT_INHERITANCE'
