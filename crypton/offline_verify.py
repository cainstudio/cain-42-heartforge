#!/usr/bin/env python3
"""Offline evidence verifier for CRYPTON manifests."""
from __future__ import annotations
import argparse, json, hashlib
from pathlib import Path

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--root', required=True)
    args = ap.parse_args()
    root = Path(args.root)
    manifest = json.loads(Path(args.manifest).read_text())
    missing, mismatches = [], []
    for rel, expected in manifest.get('files', {}).items():
        fp = root / rel
        if not fp.exists():
            missing.append(rel); continue
        actual = sha256_file(fp)
        if actual != expected:
            mismatches.append({'file': rel, 'expected': expected, 'actual': actual})
    ok = not missing and not mismatches
    print(json.dumps({'ok': ok, 'checked': len(manifest.get('files',{})), 'missing': missing, 'mismatches': mismatches}, indent=2))
    raise SystemExit(0 if ok else 1)

if __name__ == '__main__':
    main()
