# Preregistration: RSI Policy Ablation v1 (Toy SPN, bounded)

Status: PREREGISTERED before execution. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.

## Hypothesis (bounded, second-order proxy)
A failure/feedback-derived search-policy adaptation (learned from training-split outcomes only) will improve sealed-holdout true-key recovery over a frozen policy under equal budget.

## Domain
Synthetic toy SPN (2-round, 16-bit key) only. No real-world cryptography.

## Arms (equal budget 2048, same splits/seeds)
- A `frozen_beam_ddt`: existing beam_ddt policy, no adaptation (frozen baseline).
- B `adapted_policy_beam`: uses training-split outcomes to reweight/reorder DDT-delta candidate buckets before holdout search (policy adaptation). No holdout leakage.
- C `random_policy_reorder`: randomized bucket order control (same budget).
- D `no_adaptation_control`: identical to A (sanity control).

## Primary outcome
`true_key_success_rate` mean on sealed `final_test` (holdout) over 5 preregistered seeds.

## Secondary outcomes
oracle_success_rate, false_positive_rate, guesses_mean.

## Fixed parameters (preregistered)
- seeds: [20261220, 20261221, 20261222, 20261223, 20261224]
- budget: 2048
- split: make_split(seed, n_train=8, n_val=6, n_final=20, rounds=2) from crypton.benchmark_v2
- holdout: `final_test` only; adaptation may use `train`/`validation` but NEVER `final_test`.

## Decision rule
- SUPPORT (bounded): B mean true-key >= A mean + 0.10 AND B >= A on >=4/5 seeds.
- NULL/NOT SUPPORTED: otherwise.
- Any holdout leakage / execution error => INVALID.

## Controls / integrity
- Equal compute/budget.
- Sealed holdout.
- Raw per-instance records.
- Independent verifier recomputes from raw records.
- CAIN-42 authorization gate required (NO AUTHORIZATION -> NO EXECUTION).

## Limitations (predeclared)
Small sample, toy domain, proxy for "improver improvement" (not full recursive self-improvement). Confounding possible.
