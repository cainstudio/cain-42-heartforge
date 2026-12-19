#!/usr/bin/env python3
"""Verify SHA256 evidence manifests produced by HEARTFORGE runs."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--root', required=True, help='root dir that manifest paths are relative to')
    args = ap.parse_args()
    manifest = json.loads(Path(args.manifest).read_text())
    root = Path(args.root)
    ok = bad = missing = 0
    for rel, expected in manifest.items():
        p = root / rel
        if not p.exists():
            print(f'MISSING {rel}')
            missing += 1
            continue
        got = sha256(p)
        if got == expected:
            print(f'OK {rel}')
            ok += 1
        else:
            print(f'BAD {rel} expected={expected} got={got}')
            bad += 1
    print(f'SUMMARY ok={ok} bad={bad} missing={missing} total={len(manifest)}')
    return 1 if (bad or missing) else 0

if __name__ == '__main__':
    raise SystemExit(main())
