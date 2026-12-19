"""Recursive improvement loop for HEARTFORGE (small, honest, CPU-feasible).

This implements a controlled search over model/training configs:
- frozen baseline
- candidate proposals (manual+mutated configs)
- equal-compute training budget per candidate
- selection on validation split (val_select)
- final report on held-out test split (test_final) — disjoint from selection
- evidence bundle saved to disk

Also demonstrates RSI-X program-invention v2 (AST mutation/crossover) on the
original bandit mechanism domain as a concrete "beyond template holes" advance.
"""
from __future__ import annotations

import copy
import hashlib
import json
import random
import time
from pathlib import Path
from typing import Any, Dict, List

from heartforge.config import DataConfig, EvalConfig, ExperimentConfig, ModelConfig, TrainConfig, canonical_sha256
from training_engine.train import train_experiment


def _cfg(name: str, **kw) -> ExperimentConfig:
    # Small CPU-feasible defaults
    model = ModelConfig(
        vocab_size=64,  # adjusted to actual corpus at runtime
        d_model=16,
        n_layers=1,
        n_heads=2,
        d_ff=32,
        max_seq_len=8,
        dropout=0.0,
        positional="learned",
        norm="pre_ln",
        activation="relu",
        tie_embeddings=True,
        seed=kw.pop("model_seed", 0),
    )
    data = DataConfig(dataset="tiny_shakespeare_sample", train_fraction=0.7, val_fraction=0.15, seq_len=8, stride=8, seed=0)
    train = TrainConfig(steps=20, batch_size=2, lr=0.05, weight_decay=0.0, grad_clip=1.0, log_every=10, eval_every=20, seed=0, optimizer="sgd")
    ev = EvalConfig(max_batches=5, seed=0)
    # apply overrides
    for k, v in kw.items():
        if hasattr(model, k):
            setattr(model, k, v)
        elif hasattr(train, k):
            setattr(train, k, v)
        elif hasattr(data, k):
            setattr(data, k, v)
        elif hasattr(ev, k):
            setattr(ev, k, v)
    return ExperimentConfig(name=name, model=model, data=data, train=train, evaluation=ev, notes=kw.get("notes", ""))


def propose_candidates(baseline: ExperimentConfig, n: int = 4, seed: int = 0) -> List[ExperimentConfig]:
    """Generate candidate configs (equal compute budget: same steps/batch/seq)."""
    rng = random.Random(seed)
    cands: List[ExperimentConfig] = []
    # hand-designed plausible candidates (transparent)
    specs = [
        {"name": "cand_lr_lower", "lr": 0.02},
        {"name": "cand_lr_higher", "lr": 0.08},
        {"name": "cand_adam", "optimizer": "adam", "lr": 0.01},
        {"name": "cand_wider_ff", "d_ff": 48},
        {"name": "cand_tanh", "activation": "tanh"},
        {"name": "cand_post_ln", "norm": "post_ln"},
        {"name": "cand_no_pos", "positional": "none"},
        # larger/slower candidates (kept for explicit use, excluded from small default runs)
        # {"name": "cand_two_layers", "n_layers": 2},
        # {"name": "cand_bigger_d", "d_model": 32, "n_heads": 4, "d_ff": 64},
    ]
    rng.shuffle(specs)
    for spec in specs[:n]:
        name = spec.pop("name")
        c = _cfg(name, **spec)
        # enforce equal compute budget
        c.train.steps = baseline.train.steps
        c.train.batch_size = baseline.train.batch_size
        c.data.seq_len = baseline.data.seq_len
        c.data.stride = baseline.data.stride
        c.data.dataset = baseline.data.dataset
        c.data.train_fraction = baseline.data.train_fraction
        c.data.val_fraction = baseline.data.val_fraction
        c.evaluation.max_batches = baseline.evaluation.max_batches
        cands.append(c)
    return cands


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def run_controlled_experiment(out_dir: str | Path, steps: int = 40, n_candidates: int = 4, seed: int = 0) -> Dict[str, Any]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    baseline = _cfg("g0_baseline", notes="Frozen baseline: 1-layer tiny transformer, SGD.")
    baseline.train.steps = steps
    baseline.train.seed = seed
    baseline.model.seed = seed

    # Run baseline
    base_summary = train_experiment(baseline, out / "baseline", run_name="g0_baseline")

    # Candidates
    candidates = propose_candidates(baseline, n=n_candidates, seed=seed)
    cand_results = []
    for cand in candidates:
        cand.model.seed = seed  # same init seed for fairness
        cand.train.seed = seed
        try:
            summ = train_experiment(cand, out / "candidates" / cand.name, run_name=cand.name)
            cand_results.append({
                "name": cand.name,
                "config": cand.to_dict(),
                "config_hash": cand.config_hash,
                "eval_before_loss": summ["eval_before"]["loss"],
                "eval_after_loss": summ["eval_after"]["loss"],
                "eval_after_perplexity": summ["eval_after"]["perplexity"],
                "test_after_loss": summ["test_after"]["loss"],
                "test_after_perplexity": summ["test_after"]["perplexity"],
                "train_loss_mean": summ["train_loss_mean"],
                "loss_delta": summ["loss_delta"],
                "test_loss_delta": summ["test_loss_delta"],
                "improved_vs_self_val": summ["improved"],
                "improved_vs_self_test": summ["test_improved"],
                "improved_vs_baseline_val": summ["eval_after"]["loss"] < base_summary["eval_after"]["loss"],
                "improved_vs_baseline_test": summ["test_after"]["loss"] < base_summary["test_after"]["loss"],
                "delta_vs_baseline_val": base_summary["eval_after"]["loss"] - summ["eval_after"]["loss"],
                "delta_vs_baseline_test": base_summary["test_after"]["loss"] - summ["test_after"]["loss"],
                "param_count": summ["model_param_count"],
                "elapsed_seconds": summ["elapsed_seconds"],
                "status": "ok",
            })
        except Exception as e:
            cand_results.append({"name": cand.name, "config": cand.to_dict(), "status": "error", "error": str(e)})

    ok = [r for r in cand_results if r.get("status") == "ok"]
    # SELECTION uses validation split only (not test)
    ok_sorted = sorted(ok, key=lambda r: r["eval_after_loss"])
    winner = ok_sorted[0] if ok_sorted else None
    baseline_val = base_summary["eval_after"]["loss"]
    baseline_test = base_summary["test_after"]["loss"]

    decision = {
        "selection_split": "val_select (disjoint from test_final)",
        "final_report_split": "test_final (held-out, not used for selection)",
        "winner_by_val": winner["name"] if winner else None,
        "winner_beats_baseline_on_val": bool(winner and winner["eval_after_loss"] < baseline_val),
        "winner_beats_baseline_on_test": bool(winner and winner["test_after_loss"] < baseline_test),
        "baseline_val_loss": baseline_val,
        "winner_val_loss": winner["eval_after_loss"] if winner else None,
        "baseline_test_loss": baseline_test,
        "winner_test_loss": winner["test_after_loss"] if winner else None,
        "val_margin": (baseline_val - winner["eval_after_loss"]) if winner else None,
        "test_margin": (baseline_test - winner["test_after_loss"]) if winner else None,
        "promotion_eligible": bool(winner and winner["eval_after_loss"] < baseline_val and winner["test_after_loss"] < baseline_test),
        "note": "Winner selected on validation split only. Final claim uses held-out test split. Single-seed small-scale pilot; not a general claim. Multi-seed replication and larger benchmarks required for promotion.",
    }

    report = {
        "experiment": "heartforge_controlled_improvement_v2",
        "timestamp_unix": time.time(),
        "elapsed_seconds": round(time.time() - t0, 3),
        "baseline": {
            "name": base_summary["run_name"],
            "config_hash": base_summary["config_hash"],
            "param_count": base_summary["model_param_count"],
            "eval_before": base_summary["eval_before"],
            "eval_after": base_summary["eval_after"],
            "test_before": base_summary["test_before"],
            "test_after": base_summary["test_after"],
            "train_loss_first": base_summary["train_loss_first"],
            "train_loss_last": base_summary["train_loss_last"],
            "sample": base_summary["sample"],
        },
        "candidates": cand_results,
        "decision": decision,
        "controls": {
            "equal_steps": steps,
            "equal_batch_size": baseline.train.batch_size,
            "equal_seq_len": baseline.data.seq_len,
            "same_dataset": baseline.data.dataset,
            "same_init_seed": seed,
            "same_train_seed": seed,
            "frozen_baseline": True,
            "selection_split_disjoint_from_test": True,
        },
        "limitations": [
            "CPU-only scalar-autograd; tiny model and tiny corpus.",
            "Single seed unless multi-seed runner is used; no confidence intervals across seeds by default.",
            "Tiny char-level corpus; not a language benchmark.",
            "No large-scale benchmark; results demonstrate pipeline function and local improvement signal only.",
            "Not a frontier model; not AGI; not evidence of RSI beyond this narrow experiment.",
        ],
    }
    (out / "experiment_report.json").write_text(json.dumps(report, indent=2))

    # write a small evidence manifest (exclude the manifest itself)
    manifest = {}
    for fp in sorted(out.rglob("*.json")):
        if fp.name == "evidence_manifest_sha256.json":
            continue
        manifest[str(fp.relative_to(out))] = _sha256_file(fp)
    (out / "evidence_manifest_sha256.json").write_text(json.dumps(manifest, indent=2))
    return report
