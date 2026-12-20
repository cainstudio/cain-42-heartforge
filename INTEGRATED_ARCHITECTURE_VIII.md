# Integrated Architecture VIII (Implemented Increment)

## Scope
This document describes the **implemented** Evolution VIII increment on branch `research/integration-viii-evolution` (based on verified remote `research/crypton-genesis-vii` HEAD `178b4422998b228ec95d7f4f483decdf685b3a67`). It is a narrow, verifiable integration/governance step, not a claim of AGI, RSI, or real-world cryptographic breakthrough.

## Verified starting point
- Repository: `cainstudio/cain-42-heartforge`
- Remote branch inspected: `research/crypton-genesis-vii` @ `178b4422998b228ec95d7f4f483decdf685b3a67`
- Mission-stated previous HEAD: `2645cf09f44d00ffd51615305b84a6fc241150bf` (stale; remote moved)
- Default branch: `main` @ `ee2c1c9aeb0d391d8f6587dad6c079c6e6709b93`

## Components (actual code)
- `cain42/governance.py` — fail-closed authorization gate. Enforces **NO AUTHORIZATION -> NO EXECUTION**. Validates scope, target, budget, synthetic-only boundary, and emits a decision record.
- `evolution_viii/runner.py` — deterministic toy-SPN experiment runner (synthetic only). Requires authorization, writes raw per-instance records, summary, environment, decision, manifest.
- `evolution_viii/verifier.py` — independent verifier. Recomputes metrics from raw records, checks manifest hashes, flags unmanifested files, requires ALLOW decision.
- `evolution_viii/reconcile_benchmarks.py` — machine-readable reconciliation of V3 16% (cand_beam_ddt, retrospective) vs 12% (beam_ddt_reference, causal ablation) using existing evidence artifacts.
- `tests/test_evolution_viii.py` — gate deny/allow tests, manifest tamper detection, runner+verifier end-to-end, reconciliation check.
- `.github/workflows/evolution_viii_ci.yml` — CI compile + tests + reconciliation + evidence verification.

## Lifecycle (implemented)
PROPOSE (authorization JSON) → AUTHORIZE (CAIN-42 gate, fail-closed) → EXPERIMENT (deterministic runner, raw records) → EVALUATE (summary derived from raw) → VERIFY (independent recompute + manifest) → PRESERVE EVIDENCE (committed reports) → PROMOTE/REJECT (human/governance decision; not automated promotion).

## Interfaces / contracts
- Authorization input: JSON with `auth_id, issued_at, issued_by, scope, target, max_budget, approved, synthetic_only`.
- Decision record: ALLOW/DENY + reasons + auth digest + policy.
- Raw record: per-instance `{split, method, instance_index, plaintext, ciphertext, true_key, budget, ok, guesses, found_key, false_positive, true_key_recovered}`.
- Manifest: SHA-256 over every evidence file; verifier rejects missing/mismatched/unmanifested files.
- Reconciliation output: machine-readable JSON linking the two historical measurements to their source artifacts.

## Security / integrity boundaries
- Synthetic-only target enforced by gate (`synthetic_only` must be true).
- No authorization => runner refuses execution (AuthorizationError before experiment).
- Verifier does not trust summary; it recomputes from raw records.
- Tamper detection: altered or missing files fail hash verification; extra files fail unmanifested-file check.
- No real-world cryptographic targets, no key extraction from real systems.

## What this increment does NOT establish
- AGI: NOT ESTABLISHED
- RSI: EXPERIMENTAL
- LEVEL E: NOT ESTABLISHED
- No real-world cryptographic break.
- No claim that the deterministic candidate is a general improvement; evidence is limited to small toy-SPN benchmark slices.
