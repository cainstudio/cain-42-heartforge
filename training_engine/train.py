"""Training loop for HEARTFORGE tiny models (stdlib-only, CPU)."""
from __future__ import annotations

import json
import math
import random
import time
from pathlib import Path
from typing import Any, Dict, List

from foundation_models.micrograd import clip_grad
from foundation_models.transformer import make_model
from data_engine.corpus import build_char_dataset, batch_iter
from heartforge.config import canonical_sha256


def _mean(xs: List[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def evaluate_model(model, seqs: List[List[int]], max_batches: int = 20, batch_size: int = 4, seed: int = 0) -> Dict[str, Any]:
    rng = random.Random(seed)
    losses = []
    total_tokens = 0
    n = 0
    for batch in batch_iter(seqs, batch_size, rng):
        if n >= max_batches:
            break
        for seq in batch:
            loss, ntok = model.loss_on_sequence(seq)
            # loss is sum over tokens
            losses.append(loss.data / max(1, ntok))
            total_tokens += ntok
        n += 1
    mean_loss = _mean(losses)
    ppl = math.exp(min(20.0, mean_loss)) if losses else float("inf")
    return {
        "loss": mean_loss,
        "perplexity": ppl,
        "n_batches": n,
        "n_sequences": len(losses),
        "n_tokens": total_tokens,
    }


def _save_checkpoint(path: Path, model, meta: Dict[str, Any]):
    path.parent.mkdir(parents=True, exist_ok=True)
    obj = {"meta": meta, "state": model.state_dict()}
    path.write_text(json.dumps(obj))


def train_experiment(exp_cfg, out_dir: str | Path, run_name: str = "run") -> Dict[str, Any]:
    """Run a full training experiment. Returns summary dict with metrics and paths."""
    exp_cfg.validate()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # data
    data = build_char_dataset(
        name=exp_cfg.data.dataset,
        train_fraction=exp_cfg.data.train_fraction,
        val_fraction=getattr(exp_cfg.data, "val_fraction", 0.15),
        seq_len=exp_cfg.data.seq_len,
        stride=exp_cfg.data.stride,
        seed=exp_cfg.data.seed,
    )
    tok = data["tokenizer"]
    # ensure model vocab matches tokenizer
    if exp_cfg.model.vocab_size != tok.vocab_size:
        # adjust config to actual vocab (honest, recorded)
        exp_cfg.model.vocab_size = tok.vocab_size
    model = make_model(exp_cfg.model)
    params = model.parameters()

    # optimizer state
    opt = exp_cfg.train.optimizer
    m = [0.0] * len(params)  # adam first moment
    v = [0.0] * len(params)  # adam second moment
    beta1, beta2, eps_adam = 0.9, 0.999, 1e-8

    # baseline eval (before training) - on selection val and held-out test
    t0 = time.time()
    eval_before = evaluate_model(model, data["val_seqs"] or data["train_seqs"], max_batches=exp_cfg.evaluation.max_batches, batch_size=exp_cfg.train.batch_size, seed=exp_cfg.evaluation.seed)
    test_before = evaluate_model(model, data.get("test_seqs") or data["val_seqs"] or data["train_seqs"], max_batches=exp_cfg.evaluation.max_batches, batch_size=exp_cfg.train.batch_size, seed=exp_cfg.evaluation.seed + 100)

    rng = random.Random(exp_cfg.train.seed)
    train_losses: List[float] = []
    step = 0
    steps = exp_cfg.train.steps
    batch_size = exp_cfg.train.batch_size
    lr = exp_cfg.train.lr
    grad_norms: List[float] = []

    # training
    while step < steps:
        for batch in batch_iter(data["train_seqs"], batch_size, rng):
            if step >= steps:
                break
            model.zero_grad()
            batch_loss_val = 0.0
            ntok_total = 0
            # accumulate grads over batch
            for seq in batch:
                loss, ntok = model.loss_on_sequence(seq)
                # normalize by tokens and batch
                scale = 1.0 / max(1, ntok * len(batch))
                # scale gradients by multiplying loss by scale then backward
                (loss * scale).backward()
                batch_loss_val += loss.data / max(1, ntok)
                ntok_total += ntok
            gn = clip_grad(params, exp_cfg.train.grad_clip)
            grad_norms.append(gn)

            # optimizer step
            if opt == "adam":
                t = step + 1
                for i, p in enumerate(params):
                    g = p.grad
                    m[i] = beta1 * m[i] + (1 - beta1) * g
                    v[i] = beta2 * v[i] + (1 - beta2) * (g * g)
                    mh = m[i] / (1 - beta1 ** t)
                    vh = v[i] / (1 - beta2 ** t)
                    p.data -= lr * mh / (math.sqrt(vh) + eps_adam)
                    if exp_cfg.train.weight_decay:
                        p.data -= lr * exp_cfg.train.weight_decay * p.data
            else:  # sgd
                for p in params:
                    p.data -= lr * p.grad
                    if exp_cfg.train.weight_decay:
                        p.data -= lr * exp_cfg.train.weight_decay * p.data

            step += 1
            train_losses.append(batch_loss_val / max(1, len(batch)))
            if step % max(1, exp_cfg.train.log_every) == 0 or step == 1 or step == steps:
                # lightweight progress marker (no spam)
                pass

    elapsed = time.time() - t0
    eval_after = evaluate_model(model, data["val_seqs"] or data["train_seqs"], max_batches=exp_cfg.evaluation.max_batches, batch_size=batch_size, seed=exp_cfg.evaluation.seed)
    test_after = evaluate_model(model, data.get("test_seqs") or data["val_seqs"] or data["train_seqs"], max_batches=exp_cfg.evaluation.max_batches, batch_size=batch_size, seed=exp_cfg.evaluation.seed + 100)
    # also eval on train split for overfit/diagnosis signal
    eval_train_after = evaluate_model(model, data["train_seqs"][: max(1, len(data["val_seqs"]))] or data["train_seqs"], max_batches=min(10, exp_cfg.evaluation.max_batches), batch_size=batch_size, seed=exp_cfg.evaluation.seed + 1)

    # generate a small sample
    sample = generate_sample(model, tok, prompt="To ", max_new=40, seed=exp_cfg.train.seed)

    summary = {
        "run_name": run_name,
        "config": exp_cfg.to_dict(),
        "config_hash": exp_cfg.config_hash,
        "model_param_count": model.param_count(),
        "model_param_count_estimate": exp_cfg.model.param_count_estimate(),
        "data_meta": data["meta"],
        "steps_completed": step,
        "elapsed_seconds": round(elapsed, 3),
        "tokens_per_second_estimate": round((step * batch_size * exp_cfg.data.seq_len) / elapsed, 3) if elapsed > 0 else None,
        "eval_before": eval_before,
        "eval_after": eval_after,  # selection/validation split
        "test_before": test_before,  # held-out final split
        "test_after": test_after,    # held-out final split
        "eval_train_after": eval_train_after,
        "train_loss_first": train_losses[0] if train_losses else None,
        "train_loss_last": train_losses[-1] if train_losses else None,
        "train_loss_mean": _mean(train_losses),
        "grad_norm_mean": _mean(grad_norms),
        "grad_norm_max": max(grad_norms) if grad_norms else None,
        "improved": eval_after["loss"] < eval_before["loss"],
        "loss_delta": eval_before["loss"] - eval_after["loss"],
        "test_improved": test_after["loss"] < test_before["loss"],
        "test_loss_delta": test_before["loss"] - test_after["loss"],
        "sample": sample,
        "environment": {
            "python": __import__("platform").python_version(),
            "platform": __import__("platform").platform(),
            "cpu_only": True,
        },
    }

    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    _save_checkpoint(out / "checkpoint.json", model, {"config_hash": exp_cfg.config_hash, "step": step})
    (out / "train_losses.json").write_text(json.dumps(train_losses))
    return summary


def generate_sample(model, tok, prompt: str, max_new: int = 40, seed: int = 0) -> str:
    rng = random.Random(seed)
    ids = tok.encode(prompt)
    if not ids:
        ids = [0]
    for _ in range(max_new):
        ctx = ids[-model.cfg.max_seq_len:]
        logits_all = model.forward_logits(ctx)
        logits = logits_all[-1]
        # softmax sample with temperature 1.0
        m = max(v.data for v in logits)
        exps = [math.exp(min(20, v.data - m)) for v in logits]
        s = sum(exps)
        probs = [e / s for e in exps]
        r = rng.random()
        acc = 0.0
        choice = len(probs) - 1
        for i, p in enumerate(probs):
            acc += p
            if r <= acc:
                choice = i
                break
        ids.append(choice)
    return tok.decode(ids)
