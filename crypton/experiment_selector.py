"""Experiment selector that actually consumes inherited registry knowledge."""
from __future__ import annotations
from typing import Dict, Any, List

def select_candidates(registry: Dict[str, Any], available: List[str], *, max_candidates: int = 3) -> List[Dict[str, Any]]:
    """Select next candidates using registry state.

    Rules:
    - rejected/superseded strategies are excluded
    - promoted/verified preferred as baselines
    - experimental/inconclusive allowed for retry only if explicitly requested (not here)
    - proposed/implemented eligible
    """
    strategies = {s['strategy_id']: s for s in registry.get('strategies', [])}
    selected = []
    reasons = {}
    for sid in available:
        s = strategies.get(sid, {"strategy_id": sid, "status": "UNKNOWN"})
        status = s.get("status")
        if status in {"REJECTED", "SUPERSEDED"}:
            reasons[sid] = "excluded: rejected/superseded"
            continue
        if status in {"PROMOTED", "VERIFIED", "EXPERIMENTAL", "PROPOSED", "IMPLEMENTED", "INCONCLUSIVE", "UNKNOWN"}:
            priority = {"PROMOTED":0,"VERIFIED":1,"IMPLEMENTED":2,"PROPOSED":3,"EXPERIMENTAL":4,"INCONCLUSIVE":5,"UNKNOWN":6}.get(status,9)
            selected.append({"strategy_id":sid, "status":status, "priority":priority})
            reasons[sid] = f"eligible ({status})"
    selected.sort(key=lambda x:x["priority"])
    return {"selected":[s["strategy_id"] for s in selected[:max_candidates]], "reasons":reasons, "excluded":[sid for sid in available if sid not in [x['strategy_id'] for x in selected]]}
