# CAIN-42 Unified Research Index

Status: AGI: NOT ESTABLISHED | RSI: EXPERIMENTAL | LEVEL E: NOT ESTABLISHED
Scope: publication/discoverability index. This file is not scientific proof.

## Systems

### RSI-X
- Repo: https://github.com/cainstudio/cain-42-rsi-x
- Default branch: `main`
- Verified HEAD (audited this session): `4d443f380f23ded0d206a48cffe9a691cac7385f`
- Evidence: `RSI_X_EVIDENCE_INDEX.md`, `EVIDENCE_INDEX.md`, `generations/`, `results/`, `reports/` (see repo)
- Reproduction/verification: follow repo README/reproducibility docs and included verifier scripts.
- Current status: EXPERIMENTAL (published evidence package present; not independently re-run by this session).
- Known limitations: see `LIMITATIONS.md` in RSI-X repo.
- Next objective: clean-room rerun of selected G0–G10 claims with frozen baselines and independent verification.

### HEARTFORGE
- Repo: https://github.com/cainstudio/cain-42-heartforge
- Default branch: `main`
- Verified main HEAD (remote): `ee2c1c9aeb0d391d8f6587dad6c079c6e6709b93`
- Research branch (verified): `research/crypton-genesis-vii` @ `178b4422998b228ec95d7f4f483decdf685b3a67`
- Integration/evolution branch (this session): `research/integration-viii-evolution` @ `e37afbe861955f70ec70ce1fb7e8f53c0cc425fa` (contains governance+verifier+evidence increment; PR pending/see publication status)
- Evidence index: `RESEARCH_EVIDENCE_INDEX.md`
- Reproduction: `REPRODUCIBILITY.md`, `EVOLUTION_VIII_REPORT.md`, `CRYPTON/README.md`
- Verification: `evolution_viii/verifier.py`, existing crypton verification scripts/tests.
- Current status: EXPERIMENTAL / PARTIAL (evidence-rich toy research; no AGI/frontier capability claim).
- Known limitations: toy/small-scale experiments, confounded candidate gains, no external replication.
- Next objective: controlled ablations + preregistered multi-seed confirmation with independent verifier.

### CRYPTON (inside HEARTFORGE)
- Location: https://github.com/cainstudio/cain-42-heartforge/tree/research/integration-viii-evolution/crypton
- Doc: `CRYPTON/README.md`
- Evidence: `crypton/reports/benchmark_v3/`, `GENESIS_XI_*`, `GENESIS_XII_*`, `GENESIS_XIII_*`, `EVOLUTION_VIII_REPORT.md`, `reports/evolution_viii/`
- Reproduction/verification: see `CRYPTON/README.md` and `evolution_viii/reconcile_benchmarks.py`.
- Status: EXPERIMENTAL; toy synthetic only; real-world cryptographic break NOT ESTABLISHED/NOT CLAIMED.
- Limitations: oracle false positives, small 16-bit toy SPN, implementation-comparison confounds.
- Next objective: controlled ablation isolating ranking/refinement/diversity effects on frozen splits.

## Related (audited/published this session)
### LSD
- Repo: https://github.com/cainstudio/cain42-lsd-large-scale-discovery
- Default branch main: `3d2929cc9fdb466721cc7d576a5d0bb2ae873885`
- Evolution branch: `evolution/genesis-v2-audit` @ `fc330d6e0c438f66f76780311de500b50eeb0c80`
- Evidence: `EVOLUTION_V2_REPORT.md`, `results/evolution_v2/EVOLUTION_V2_RESULTS.json`
- Status: EXPERIMENTAL; L4/L5/L6 NOT ESTABLISHED; prototype null/partial transfer result.

## Publication / discrepancy notes
- HEARTFORGE default-branch head (`main`) differs from research branch head (`research/crypton-genesis-vii`). Historical publication-status files in research branches may reference prior SHAs; treat remote SHAs above as verified current state for this audit.
- Mission-stated prior HEARTFORGE HEAD `2645cf09f44d00ffd51615305b84a6fc241150bf` was not the remote HEAD at audit time; actual remote `research/crypton-genesis-vii` HEAD was `178b4422998b228ec95d7f4f483decdf685b3a67`.
- No evidence was deleted/overwritten by this session.

## Status vocabulary
PASS / PARTIAL / FAILED / NULL / NOT TESTED / NOT ESTABLISHED.
