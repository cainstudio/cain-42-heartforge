"""Minimal fail-closed governance gate.

This module enforces: NO AUTHORIZATION -> NO EXECUTION.
It does not claim to be a full production CAIN-42 deployment; it is a
repository-local, auditable control used by experiment runners.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


def _canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


@dataclass
class Authorization:
    auth_id: str
    issued_at: str
    issued_by: str
    scope: str  # e.g. "crypton.toy_spn.benchmark"
    target: str
    max_budget: int
    approved: bool
    note: str = ""
    # explicit safety boundary
    synthetic_only: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def digest(self) -> str:
        return sha256_text(_canon(self.to_dict()))


class AuthorizationError(RuntimeError):
    pass


def load_authorization(path: str | Path) -> Authorization:
    p = Path(path)
    data = json.loads(p.read_text())
    required = ["auth_id", "issued_at", "issued_by", "scope", "target", "max_budget", "approved", "synthetic_only"]
    missing = [k for k in required if k not in data]
    if missing:
        raise AuthorizationError(f"authorization missing fields: {missing}")
    return Authorization(**{k: data[k] for k in Authorization.__annotations__.keys() if k in data})


def require_authorization(auth: Authorization, *, scope: str, target: str, requested_budget: int) -> Dict[str, Any]:
    """Fail-closed authorization check. Returns a decision record."""
    reasons = []
    if not auth.approved:
        reasons.append("approved is false")
    if not auth.synthetic_only:
        reasons.append("synthetic_only is false (real-world targets are forbidden)")
    if auth.scope != scope:
        reasons.append(f"scope mismatch: {auth.scope} != {scope}")
    if auth.target != target:
        reasons.append(f"target mismatch: {auth.target} != {target}")
    if requested_budget > int(auth.max_budget):
        reasons.append(f"budget {requested_budget} exceeds authorized max {auth.max_budget}")
    if requested_budget < 0:
        reasons.append("negative budget")
    decision = {
        "decision": "ALLOW" if not reasons else "DENY",
        "reasons": reasons,
        "scope": scope,
        "target": target,
        "requested_budget": requested_budget,
        "auth_digest": auth.digest(),
        "auth_id": auth.auth_id,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "policy": "NO AUTHORIZATION -> NO EXECUTION",
    }
    if reasons:
        raise AuthorizationError("DENY: " + "; ".join(reasons))
    return decision


def write_decision(path: str | Path, decision: Dict[str, Any]) -> None:
    Path(path).write_text(json.dumps(decision, indent=2, ensure_ascii=False) + "\n")
