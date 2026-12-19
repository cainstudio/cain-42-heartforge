#!/usr/bin/env python3
"""Run HEARTFORGE baseline + controlled improvement experiment (CPU-feasible)."""
from __future__ import annotations
import json, os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from recursive_improvement.experiment_loop import run_controlled_experiment

def main():
    out = ROOT / "reports" / "baseline_run"
    out.mkdir(parents=True, exist_ok=True)
    # Small but real: 40 steps, 3 candidates (keeps runtime manageable on CPU scalar autograd)
    steps = int(os.environ.get("HEARTFORGE_STEPS", "40"))
    n_cand = int(os.environ.get("HEARTFORGE_CANDIDATES", "3"))
    seed = int(os.environ.get("HEARTFORGE_SEED", "0"))
    print(f"[HEARTFORGE] starting controlled experiment steps={steps} candidates={n_cand} seed={seed}")
    t0 = time.time()
    report = run_controlled_experiment(out, steps=steps, n_candidates=n_cand, seed=seed)
    elapsed = time.time() - t0
    print(f"[HEARTFORGE] done in {elapsed:.1f}s")
    d = report["decision"]
    print(json.dumps({
        "baseline_val_loss": d["baseline_val_loss"],
        "baseline_test_loss": d["baseline_test_loss"],
        "winner_by_val": d["winner_by_val"],
        "winner_val_loss": d["winner_val_loss"],
        "winner_test_loss": d["winner_test_loss"],
        "winner_beats_baseline_on_val": d["winner_beats_baseline_on_val"],
        "winner_beats_baseline_on_test": d["winner_beats_baseline_on_test"],
        "promotion_eligible": d["promotion_eligible"],
        "n_candidates_ok": sum(1 for c in report["candidates"] if c.get("status")=="ok"),
    }, indent=2))
    # also write a compact summary
    (ROOT / "reports" / "latest_summary.json").write_text(json.dumps(report["decision"], indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
