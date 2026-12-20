# Preregistration: RSI Policy Selection v2 (toy SPN, bounded)

Preregistered before execution. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.

## Hypothesis
A policy-selection improver that evaluates candidate search policies on the training split and selects the best (by true-key rate) will outperform a frozen baseline policy on a sealed holdout under equal holdout-search budget.

## Mechanism (second-order proxy)
Improver selects among a fixed candidate set of deterministic delta-ordering policies using TRAIN-split performance only. Selected policy is then applied to sealed HOLDOUT. This is policy-selection (meta) not task-solution.

## Arms
- A frozen baseline (base DDT delta order)
- B policy-selection improver (chooses best policy on train split; ties -> baseline)
- C random-policy control (randomly chosen policy from same set, seeded)
- D oracle-upper-bound-on-train (reports train-selected but also evaluated; not used for claim)

## Fixed parameters
- seeds [20261220..20261224]
- budget 2048 per holdout evaluation (equal)
- selection budget: 512 per train evaluation per candidate policy (declared; selection cost reported separately)
- split: make_split(seed,n_train=8,n_val=6,n_final=20,rounds=2)
- holdout: final_test only

## Decision rule
SUPPORTED (bounded): B mean true-key on holdout >= A mean + 0.10 AND B>=A on >=4/5 seeds.
NULL/NOT SUPPORTED otherwise.

## Multi-generation / inheritance
Gen2: apply Gen1-selected policy to new seed-block holdout (seed+1000) without reselection vs frozen/reselected controls.

## Integrity
Raw records, manifest, independent recompute verifier, CAIN-42 auth gate, synthetic only.
