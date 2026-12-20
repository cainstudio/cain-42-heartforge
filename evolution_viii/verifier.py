"""Independent verifier for evolution_viii outputs.

Checks:
- manifest hashes match files
- authorization decision exists and is ALLOW
- recomputes summary metrics from raw_records.json independently
- compares recomputed metrics to summary.json
- verifies NO AUTHORIZATION -> NO EXECUTION policy marker
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evolution_viii.manifest import sha256_file


def load_json(p: Path):
    return json.loads(p.read_text())


def verify(out_dir: str | Path) -> dict:
    out = Path(out_dir)
    errors = []
    checks = []

    # manifest
    manifest_path = out / "manifest_sha256.json"
    if not manifest_path.exists():
        errors.append("missing manifest_sha256.json")
    else:
        manifest = load_json(manifest_path)
        for rel, expected in manifest.items():
            p = out / rel
            if not p.exists():
                errors.append(f"manifest file missing: {rel}")
                continue
            actual = sha256_file(p)
            if actual != expected:
                errors.append(f"hash mismatch: {rel}")
        # detect unmanifested files
        actual_files = {str(p.relative_to(out)) for p in sorted(out.rglob('*')) if p.is_file() and p.name != 'manifest_sha256.json'}
        unmanifested = sorted(actual_files - set(manifest.keys()))
        if unmanifested:
            errors.append(f"unmanifested files present: {unmanifested}")
        checks.append({"check": "manifest_hashes", "ok": not any(e.startswith('hash mismatch') or e.startswith('manifest file missing') or e.startswith('unmanifested') for e in errors), "files_checked": len(manifest), "unmanifested": unmanifested})

    # authorization
    decision_path = out / "authorization_decision.json"
    if not decision_path.exists():
        errors.append("missing authorization_decision.json")
    else:
        decision = load_json(decision_path)
        ok = decision.get("decision") == "ALLOW" and decision.get("policy") == "NO AUTHORIZATION -> NO EXECUTION"
        if not ok:
            errors.append("authorization decision not ALLOW or policy missing")
        checks.append({"check": "authorization_allow", "ok": ok, "decision": decision.get("decision")})

    # recompute from raw
    raw_path = out / "raw_records.json"
    summary_path = out / "summary.json"
    if not raw_path.exists() or not summary_path.exists():
        errors.append("missing raw_records.json or summary.json")
    else:
        raw = load_json(raw_path)["records"]
        summary = load_json(summary_path)
        recomputed = {}
        for rec in raw:
            split = rec["split"]; method = rec["method"]
            recomputed.setdefault(split, {}).setdefault(method, [])
            recomputed[split][method].append(rec)
        mismatches = []
        for split, methods in recomputed.items():
            for method, recs in methods.items():
                n = len(recs)
                oracle = sum(1 for r in recs if r["ok"]) / n
                true_key = sum(1 for r in recs if r["true_key_recovered"]) / n
                fp = sum(1 for r in recs if r["false_positive"]) / n
                guesses = sum(r["guesses"] for r in recs) / n
                reported = summary["summary"][split][method]
                # compare with tolerance for float formatting? values should be exact from same math
                for key, val in [("n", n), ("oracle_success_rate", oracle), ("true_key_success_rate", true_key), ("false_positive_rate", fp), ("guesses_mean", guesses)]:
                    if abs(float(reported[key]) - float(val)) > 1e-9:
                        mismatches.append({"split": split, "method": method, "field": key, "reported": reported[key], "recomputed": val})
        ok = len(mismatches) == 0
        if not ok:
            errors.append(f"summary mismatch: {mismatches[:3]}")
        checks.append({"check": "independent_recompute_matches_summary", "ok": ok, "records": len(raw), "mismatches": mismatches})

    # basic sanity: no real-world claim markers
    # (we don't scan everything; just confirm note exists)
    if summary_path.exists():
        summary = load_json(summary_path)
        note = summary.get("note", "")
        ok = "synthetic" in note.lower() and "not real-world" in note.lower()
        if not ok:
            errors.append("summary missing synthetic/non-real-world note")
        checks.append({"check": "synthetic_scope_note", "ok": ok})

    result = {"ok": len(errors) == 0, "errors": errors, "checks": checks}
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="reports/evolution_viii")
    args = ap.parse_args()
    res = verify(args.dir)
    print(json.dumps(res, indent=2))
    raise SystemExit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
