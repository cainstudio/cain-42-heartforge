"""Raw per-instance record utilities."""
from __future__ import annotations
import json, hashlib
from pathlib import Path
from typing import Dict, Any, List

def record_hash(rec: Dict[str,Any]) -> str:
    # hash stable fields (exclude runtime variability)
    keep = {k:rec[k] for k in sorted(rec) if k not in {'runtime_s'}}
    return hashlib.sha256(json.dumps(keep, sort_keys=True).encode()).hexdigest()

def write_records(path: Path, records: List[Dict[str,Any]]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w') as f:
        for r in records:
            r2=dict(r); r2['record_hash']=record_hash(r2)
            f.write(json.dumps(r2, sort_keys=True) + '\n')

def read_records(path: Path) -> List[Dict[str,Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

def aggregate(records: List[Dict[str,Any]]) -> Dict[str,Any]:
    n=len(records)
    true_ok=sum(1 for r in records if r['true_key_success'])
    oracle=sum(1 for r in records if r['oracle_match'])
    fp=sum(1 for r in records if r['false_positive'])
    fail=sum(1 for r in records if r['failure'])
    return {'n':n,'true_key_success_count':true_ok,'true_key_success_rate':true_ok/n if n else 0,
            'oracle_match_count':oracle,'oracle_match_rate':oracle/n if n else 0,
            'false_positive_count':fp,'false_positive_rate':fp/n if n else 0,
            'failure_count':fail,'failure_rate':fail/n if n else 0}
