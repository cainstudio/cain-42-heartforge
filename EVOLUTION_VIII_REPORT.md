# Evolution VIII Report (Implemented / Tested)

## Status
- AGI: NOT ESTABLISHED
- RSI: EXPERIMENTAL
- LEVEL E: NOT ESTABLISHED
- Scope: synthetic toy-SPN only. No real-world cryptographic break.

## Repository / branch
- Repo: `cainstudio/cain-42-heartforge`
- Base remote branch: `research/crypton-genesis-vii` @ `178b4422998b228ec95d7f4f483decdf685b3a67` (verified)
- Mission-stated prior HEAD (stale): `2645cf09f44d00ffd51615305b84a6fc241150bf`
- Working branch: `research/integration-viii-evolution`

## What was implemented
1. **CAIN-42 local governance gate** (`cain42/governance.py`): fail-closed authorization; denies missing/false approval, scope mismatch, target mismatch, budget overrun, non-synthetic target. Policy: `NO AUTHORIZATION -> NO EXECUTION`.
2. **Deterministic governed experiment runner** (`evolution_viii/runner.py`): requires auth, runs toy-SPN benchmark, writes raw per-instance records + summary + env + decision + manifest.
3. **Independent verifier** (`evolution_viii/verifier.py`): recomputes metrics from raw records (not summary), verifies SHA-256 manifest, rejects missing/mismatched/unmanifested files, requires ALLOW decision.
4. **Machine-readable benchmark reconciliation** (`evolution_viii/reconcile_benchmarks.py`): confirms V3 `cand_beam_ddt` true-key 16% vs causal ablation `beam_ddt_reference` 12% are different implementations/runs (same metric definition, different implementation) using existing evidence JSONs.
5. **Tests** (`tests/test_evolution_viii.py`): gate deny/allow, tamper detection, end-to-end runner+verifier, reconciliation check.
6. **CI** (`.github/workflows/evolution_viii_ci.yml`): compile, smoke tests, evolution tests, reconciliation, evidence verification.

## Evidence produced
- `reports/evolution_viii/authorization.json` (input)
- `reports/evolution_viii/authorization_decision.json` (ALLOW, gate record)
- `reports/evolution_viii/raw_records.json` (170 per-instance records, single governed run)
- `reports/evolution_viii/summary.json` (single governed run summary)
- `reports/evolution_viii/multiseed_summary.json` (5-seed aggregate, same framework)
- `reports/evolution_viii/BENCHMARK_RECONCILIATION.json` (machine-readable reconciliation)
- `reports/evolution_viii/manifest_sha256.json` (SHA-256 manifest)

## Measured results (synthetic toy SPN, 2 rounds, 16-bit key, budget 2048)

### Single governed run (seed=20261220, n_final=20)
From `summary.json` (independently recomputed by verifier):
- `baseline_random_budget`: oracle 0.15, true-key 0.10, FP 0.05, guesses_mean 1958.7
- `baseline_ddt_guided`: oracle 0.00, true-key 0.00, FP 0.00, guesses_mean 2048.0
- `reference_beam_ddt_rng`: oracle 0.40, true-key 0.25, FP 0.15, guesses_mean 1757.4
- `candidate_beam_ddt_deterministic`: oracle 0.45, true-key 0.30, FP 0.15, guesses_mean 1551.25
- `control_exhaustive_16bit_upper_bound`: oracle 0.00, true-key 0.00, FP 0.00, guesses_mean 2048.0 (budget-limited; not actually exhaustive at 2048)

### 5-seed aggregate (final_test, seeds 20261220-20261224)
From `multiseed_summary.json`:
- `baseline_random_budget`: true-key mean 0.03, oracle 0.09, FP 0.06
- `baseline_ddt_guided`: true-key mean 0.02, oracle 0.06, FP 0.04
- `reference_beam_ddt_rng`: true-key mean 0.08, oracle 0.24, FP 0.16
- `candidate_beam_ddt_deterministic`: true-key mean 0.24, oracle 0.45, FP 0.21
- `control_exhaustive_16bit_upper_bound`: true-key mean 0.02, oracle 0.06, FP 0.04 (budget-limited)

## Interpretation (honest)
- The deterministic candidate scored higher than the reference beam on these 5 seeds, but the comparison is **confounded**: the candidate uses a full 2048-candidate beam with no shuffle and deterministic linear fallback, while the reference uses a 512-candidate shuffled beam plus refinement plus RNG fallback. This is a method-structure difference, not an isolated "determinism improves search" proof.
- The result is **measured and reproducible** within this framework, but **not a confirmed general improvement**. It should be treated as a hypothesis-generating observation requiring controlled ablation (same beam size/fallback, only shuffle removed) and independent replication.
- The "exhaustive upper bound" control is mislabeled for budget 2048: it is budget-limited and behaved poorly under this order/budget. Naming should be corrected in future runs.
- Oracle-success remains inflated by false positives (consistent with prior V3 finding). True-key metric is reported.

## Benchmark discrepancy reconciliation (Mission 6)
`reports/evolution_viii/BENCHMARK_RECONCILIATION.json` confirms using repo evidence:
- V3 retrospective: `cand_beam_ddt` true-key 16% (oracle 31%, FP 15%, n=100)
- Causal ablation: `beam_ddt_reference` true-key 12% (oracle 24%, FP 12%, 5-seed mean)
- Same metric definition, **different implementation/run**. Not comparable as same-method runs. Historical results preserved.

## Tests executed
- `python -m compileall -q cain42 evolution_viii crypton tests` (pass)
- `python tests/test_evolution_viii.py` (7/7 pass)
- `python evolution_viii/reconcile_benchmarks.py` (pass, RECONCILED)
- `python evolution_viii/verifier.py --dir reports/evolution_viii` (pass)

## Limitations / failures
- No new scalable cryptanalytic algorithm. Toy 2-round 16-bit SPN only.
- Single-seed governed run + 5-seed aggregate; small sample, no external replication.
- Candidate comparison confounded by method-structure differences.
- Control naming/error (`control_exhaustive_16bit_upper_bound` not exhaustive at budget 2048).
- CAIN-42 gate is local/auditable but not a full production authorization service.
- No networked CI run was observed in this session; workflow added but not executed by GitHub here.
- Did not modify historical evidence.

## Reproduction
```bash
python -m compileall -q cain42 evolution_viii crypton tests
python tests/test_evolution_viii.py
python evolution_viii/reconcile_benchmarks.py
python evolution_viii/runner.py --auth reports/evolution_viii/authorization.json --out reports/evolution_viii --seed 20261220 --budget 2048
python evolution_viii/verifier.py --dir reports/evolution_viii
```
