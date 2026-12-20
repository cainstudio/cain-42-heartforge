from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any, Dict

def canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def sha256_file(path: str | Path) -> str:
    return sha256_bytes(Path(path).read_bytes())

def write_json(path: str | Path, obj: Any) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

def build_manifest(root: str | Path, exclude_names=("manifest_sha256.json",)) -> Dict[str, str]:
    root = Path(root)
    manifest = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.name not in exclude_names:
            manifest[str(p.relative_to(root))] = sha256_file(p)
    return manifest
