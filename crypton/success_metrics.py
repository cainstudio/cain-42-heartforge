"""Strict success classification for toy cryptanalysis benchmarks.

Classes:
- TRUE_KEY_SUCCESS: recovered key == ground-truth secret key.
- ORACLE_MATCH: candidate matches oracle on observed check but is not the true key.
- FALSE_POSITIVE: oracle-matching candidate that is not the true key (same as oracle match, named for reporting).
- FAILURE: no qualifying candidate found within budget.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List

@dataclass(frozen=True)
class Outcome:
    status: str  # TRUE_KEY_SUCCESS | ORACLE_MATCH_FALSE_POSITIVE | FAILURE
    true_key_success: bool
    oracle_match: bool
    false_positive: bool
    failure: bool
    found_key: int | None
    actual_key: int

def classify(found_key: int | None, actual_key: int, oracle_match: bool) -> Outcome:
    if found_key is None:
        return Outcome("FAILURE", False, False, False, True, None, actual_key)
    is_true = (found_key == actual_key)
    # oracle_match should be true if found; but we trust the explicit signal
    if is_true:
        return Outcome("TRUE_KEY_SUCCESS", True, True, False, False, found_key, actual_key)
    if oracle_match:
        return Outcome("ORACLE_MATCH_FALSE_POSITIVE", False, True, True, False, found_key, actual_key)
    # found a key but oracle says no - shouldn't happen; treat as failure/bug
    return Outcome("FAILURE", False, False, False, True, found_key, actual_key)

def aggregate(outcomes: List[Outcome]) -> Dict[str, Any]:
    n = len(outcomes)
    true_ok = sum(1 for o in outcomes if o.true_key_success)
    oracle = sum(1 for o in outcomes if o.oracle_match)
    fp = sum(1 for o in outcomes if o.false_positive)
    fail = sum(1 for o in outcomes if o.failure)
    return {
        "n": n,
        "true_key_success_count": true_ok,
        "true_key_success_rate": true_ok/n if n else 0.0,
        "oracle_match_count": oracle,
        "oracle_match_rate": oracle/n if n else 0.0,
        "false_positive_count": fp,
        "false_positive_rate": fp/n if n else 0.0,
        "failure_count": fail,
        "failure_rate": fail/n if n else 0.0,
    }
