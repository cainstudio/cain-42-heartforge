"""Automated strategy promotion/rejection engine.

Consumes strategy registry + verified evidence. Does NOT self-certify: decisions
must pass independent verification (promotion_verifier) before registry update is accepted.
"""
from __future__ import annotations
import json, hashlib, time
from pathlib import Path
from typing import Dict, Any, List

ALLOWED = {"PROPOSED","IMPLEMENTED","EXPERIMENTAL","VERIFIED","PROMOTED","REJECTED","INCONCLUSIVE","SUPERSEDED"}

def load_registry(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text())

def save_registry(path: Path, reg: Dict[str, Any]) -> None:
    reg["updated_unix"] = int(time.time())
    path.write_text(json.dumps(reg, indent=2) + "\n")

def find_strategy(reg: Dict[str, Any], strategy_id: str) -> Dict[str, Any]:
    for s in reg.get("strategies", []):
        if s.get("strategy_id") == strategy_id:
            return s
    raise KeyError(strategy_id)

def decide_promotion(*, strategy: Dict[str, Any], evidence: Dict[str, Any], criteria: Dict[str, Any]) -> Dict[str, Any]:
    """Return a decision record. Does not mutate registry."""
    sid = strategy["strategy_id"]
    status = strategy.get("status")
    # blocked states
    if status in {"REJECTED","SUPERSEDED"}:
        return {"strategy_id":sid, "decision":"BLOCKED", "reason":"strategy is rejected/superseded; cannot promote", "evidence_ref":evidence.get("ref")}
    # required evidence
    required = ["manifest_verified","tests_passed","equal_compute","primary_metric","baseline_primary_metric","seeds","per_seed_direction","min_improvement","independent_verifier_ok"]
    missing = [k for k in required if k not in evidence]
    if missing:
        return {"strategy_id":sid, "decision":"INCONCLUSIVE", "reason":f"missing evidence fields: {missing}", "missing":missing}
    if not evidence["manifest_verified"] or not evidence["tests_passed"] or not evidence["independent_verifier_ok"]:
        return {"strategy_id":sid, "decision":"BLOCKED", "reason":"manifest/tests/independent verifier not ok"}
    if not evidence["equal_compute"]:
        return {"strategy_id":sid, "decision":"BLOCKED", "reason":"equal compute not satisfied"}
    # oracle-only improvement is not true-key improvement
    if evidence.get("metric_type") != "TRUE_KEY_SUCCESS":
        return {"strategy_id":sid, "decision":"BLOCKED", "reason":"primary metric must be TRUE_KEY_SUCCESS (oracle-match insufficient)"}
    improvement = evidence["primary_metric"] - evidence["baseline_primary_metric"]
    threshold = criteria.get("min_improvement", 0.10)
    min_seeds = criteria.get("min_seeds_direction", 4)
    total_seeds = evidence["seeds"]
    dir_ok = evidence["per_seed_direction"]
    if improvement >= threshold and dir_ok >= min_seeds:
        return {"strategy_id":sid, "decision":"PROMOTE", "reason":"meets preregistered threshold and direction", "improvement":improvement, "threshold":threshold}
    # if clearly worse or fails threshold with enough data
    if total_seeds >= criteria.get("min_total_seeds",5) and (improvement < 0 or dir_ok < max(1,total_seeds//2)):
        return {"strategy_id":sid, "decision":"REJECT", "reason":"fails improvement/direction criteria", "improvement":improvement, "threshold":threshold}
    return {"strategy_id":sid, "decision":"INCONCLUSIVE", "reason":"insufficient directional evidence", "improvement":improvement}

def apply_decision(reg: Dict[str, Any], decision: Dict[str, Any], *, verifier_approved: bool) -> Dict[str, Any]:
    """Apply decision only if verifier approved."""
    if not verifier_approved:
        return {"applied": False, "reason": "independent verifier did not approve"}
    sid = decision["strategy_id"]
    strat = find_strategy(reg, sid)
    d = decision["decision"]
    if d == "PROMOTE":
        strat["status"] = "PROMOTED"
    elif d == "REJECT":
        strat["status"] = "REJECTED"
    elif d == "INCONCLUSIVE":
        strat["status"] = "INCONCLUSIVE"
    elif d == "BLOCKED":
        # do not promote; keep status
        pass
    strat.setdefault("decision_history", []).append({**decision, "applied_unix": int(time.time()), "verifier_approved": True})
    return {"applied": True, "strategy_id": sid, "new_status": strat["status"]}
