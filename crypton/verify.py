"""Evidence manifest and verification utilities."""
from __future__ import annotations
import hashlib, json, os
from pathlib import Path
from typing import Dict, Any, List

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

def build_manifest(root: Path, include_dirs: List[str] = None) -> Dict[str, Any]:
    if include_dirs is None:
        include_dirs = ["crypton", "experiments", "reports", "proofs", "data"]
    files = {}
    for d in include_dirs:
        p = root / d
        if not p.exists(): continue
        for fp in sorted(p.rglob("*")):
            if fp.is_file():
                rel = str(fp.relative_to(root))
                files[rel] = sha256_file(fp)
    return {"root": str(root), "file_count": len(files), "files": files}

def verify_manifest(manifest: Dict[str, Any], root: Path) -> Dict[str, Any]:
    mismatches = []
    missing = []
    for rel, expected in manifest.get("files", {}).items():
        fp = root / rel
        if not fp.exists():
            missing.append(rel); continue
        actual = sha256_file(fp)
        if actual != expected:
            mismatches.append({"file": rel, "expected": expected, "actual": actual})
    return {
        "ok": len(mismatches) == 0 and len(missing) == 0,
        "checked": len(manifest.get("files", {})),
        "missing": missing,
        "mismatches": mismatches,
    }

