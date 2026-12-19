# HEARTFORGE × RSI-X System Audit (2026-12-19)

## Scope
Local audit of accessible assets in `/root`, `/tmp/opencode`, `/opt`, and local git repos. No credentials exposed. No destructive actions.

## Environment (measured)
- Host: Linux vultr 7.0.0-44-generic x86_64, Ubuntu/glibc 2.43 (from Python platform)
- CPU: 6 cores
- RAM: 15 GiB (10 GiB available at audit time)
- Disk: 300G total, 210G available on /
- GPU: none detected (`nvidia-smi` not present / no NVIDIA GPU)
- Python: 3.14.4
- ML packages: torch/numpy/transformers NOT installed in system Python (pip list shows stdlib/OS packages mostly)
- Network: GitHub API reachable (public repo check succeeded)

## Assets found

### RSI-X (primary research code/evidence)
- `/tmp/opencode/rsix-audit` — git repo, remote `https://github.com/cainstudio/cain-42-rsi-x.git`, branch `research/audit-and-c2plus` (HEAD `c430266`). Contains G0-G10 snapshots, invention engine, experiments, controls, reports, verification tools. **Real evidence package.**
- `/root/RSI-X` — non-git local copy/snapshot (files present: run_rsix.py, run_campaign2.py, generations, experiments, improver, inventions, reports). Treat as local working copy; not authoritative over git repo.
- `/root/la-rsix-2026-12-18` — local workspace with `10_working`, `20_experiments`, `30_new_evidence` etc. (LA session artifacts).

### HEARTFORGE
- `/tmp/opencode/heartforge` — local git repo, **no commits, no remote configured**. Contains a real but small CPU-only scalar-autograd transformer baseline (micrograd + tiny transformer + char dataset + training loop + controlled experiment loop + AST program invention v2 demo). Smoke run artifacts exist (`reports/smoke/*`, `reports/timing/*`).
- No existing public GitHub repo named `cainstudio/cain-42-heartforge` (GitHub API returned 404 on 2026-12-19).

### CAIN / other
- `/tmp/opencode/cain-repo` — git clone of local `/root/cain-repo.git`, empty master.
- Multiple CAIN backup/archive dirs under `/root` and `/var/lib` (not modified).

## Actual implemented HEARTFORGE capabilities (inspected)
- **Implemented/Tested (local smoke):** scalar autograd (`foundation_models/micrograd.py`), tiny decoder-only transformer (`foundation_models/transformer.py`), char tokenizer/corpus (`data_engine/corpus.py`), training/eval loop (`training_engine/train.py`), config hashing (`heartforge/config.py`), controlled candidate experiment loop (`recursive_improvement/experiment_loop.py`), AST mutation/crossover program invention (`recursive_improvement/program_invention.py`), run scripts.
- **Not implemented:** real tokenizer (BPE), real dataset ingestion/download pipeline, PyTorch/JAX training backend, GPU/distributed training, checkpoints beyond JSON scalar params, model registry DB, multi-seed statistical runner, benchmark harness beyond tiny char loss, multimodal, MoE, SSM, long-context, RLHF/DPO/GRPO, frontier-scale model.

## RSI-X actual invention capability (inspected)
- `improver/invention_engine/invent.py`: template-hole synthesis (6 templates) + bounded AST numeric mutation over archive; AST-validated + sandbox probe; provenance recorded. This is beyond pure parameter grid in form, but still bounded by human-authored templates/operators/validator.
- `recursive_improvement/program_invention.py` (heartforge): AST constant/cmp mutation + statement-splice crossover + behavior-signature novelty archive. **Real improvement over template-hole-only generation** (structural code edits), but still bounded/operator-defined and evaluated only on toy bandit probe by default.

## Key bottlenecks
1. **Compute:** no GPU; pure-Python scalar autograd makes real model training extremely slow.
2. **No ML stack installed:** cannot run PyTorch/Transformers/TRL/DeepSpeed without environment change.
3. **Evaluation scale:** tiny synthetic/char corpora; no independent benchmark.
4. **Invention scope:** RSI-X invention operators are human-authored; no learned proposal model.
5. **Selection leakage risk:** earlier loop selected on same val split (fixed in local code to disjoint val_select/test_final).
6. **Publication:** no `gh` CLI; git credentials exist locally but repo creation/push requires careful authenticated action.

## What can be honestly completed now
- Real audit + research KB (this report).
- Real code hardening (3-way split, test reporting, evidence manifests, tests).
- Real tiny CPU baseline training run with measured before/after metrics.
- Real AST program-invention demonstration with provenance.
- Local git commit(s) in `/tmp/opencode/heartforge`.
- Public GitHub publication only if authenticated remote can be created/pushed without exposing credentials.

## Status labels
- AGI: NOT ESTABLISHED.
- RSI: EXPERIMENTAL.
- FULL RSI: NOT ESTABLISHED.
