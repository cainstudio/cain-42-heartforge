"""Independent verifier for promotion decisions. Does not import promotion_engine."""
from __future__ import annotations
from typing import Dict, Any

def verify_decision(*, strategy: Dict[str, Any], evidence: Dict[str, Any], criteria: Dict[str, Any], decision: Dict[str, Any]) -> Dict[str, Any]:
    sid = strategy.get("strategy_id")
    reasons = []
    ok = True
    if decision.get("strategy_id") != sid:
        ok=False; reasons.append("strategy_id mismatch")
    status = strategy.get("status")
    d = decision.get("decision")
    # recompute
    required = ["manifest_verified","tests_passed","equal_compute","primary_metric","baseline_primary_metric","seeds","per_seed_direction","min_improvement","independent_verifier_ok"]
    missing = [k for k in required if k not in evidence]
    if status in {"REJECTED","SUPERSEDED"}:
        expected = "BLOCKED"
    elif missing:
        expected = "INCONCLUSIVE"
    elif not evidence.get("manifest_verified") or not evidence.get("tests_passed") or not evidence.get("independent_verifier_ok"):
        expected = "BLOCKED"
    elif not evidence.get("equal_compute"):
        expected = "BLOCKED"
    elif evidence.get("metric_type") != "TRUE_KEY_SUCCESS":
        expected = "BLOCKED"
    else:
        improvement = evidence["primary_metric"] - evidence["baseline_primary_metric"]
        threshold = criteria.get("min_improvement", 0.10)
        min_seeds = criteria.get("min_seeds_direction", 4)
        total_seeds = evidence["seeds"]
        dir_ok = evidence["per_seed_direction"]
        if improvement >= threshold and dir_ok >= min_seeds:
            expected = "PROMOTE"
        elif total_seeds >= criteria.get("min_total_seeds",5) and (improvement < 0 or dir_ok < max(1,total_seeds//2)):
            expected = "REJECT"
        else:
            expected = "INCONCLUSIVE"
    if d != expected:
        ok=False; reasons.append(f"decision {d} != expected {expected}")
    # tamper/evidence sanity
    if evidence.get("metric_type") == "TRUE_KEY_SUCCESS":
        pass
    elif d == "PROMOTE":
        ok=False; reasons.append("cannot promote non-TRUE_KEY_SUCCESS metric")
    return {"ok": ok, "expected": expected, "got": d, "reasons": reasons}
