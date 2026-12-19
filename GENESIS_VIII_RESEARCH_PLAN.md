# GENESIS VIII Research Plan

## Objective
Use V2/V3 evidence to isolate why beam_ddt outperforms baselines on the authorized toy SPN benchmark, then test a new candidate under strict true-key measurement.

## What is known (verified)
- V2 (3 seeds, 10 final/seed): beam_ddt 0.30, ablation 0.233, random 0.133, ddt_guided 0.033.
- V3 (5 seeds, 20 final/seed, preregistered): beam_ddt 0.31 [0.287,0.333], ablation_no_diversity 0.19, diversity_beam 0.16, ddt_guided 0.07, random 0.05.
- V3 primary hypothesis (diversity_beam > beam_ddt +0.10): NOT SUPPORTED (negative).

## Mechanism hypotheses (to test)
A. DDT ranking contributes. (evidence so far: weak/negative when used alone)
B. Beam exploration contributes.
C. Local bit-score refinement contributes. (plausible; beam_ddt/ablation both include local refinement)
D. Interaction matters.

## Next controlled comparison (proposed, not yet run)
- ranking_only
- refinement_only (no DDT ranking)
- ranking_plus_refinement (beam_ddt reference)
- new candidate combining only supported components
Primary metric: TRUE_KEY_SUCCESS. Secondary: ORACLE_MATCH, FALSE_POSITIVE, guesses/runtime.

## Constraints
Authorized toy targets only. Equal budgets. Frozen splits. No final-test tuning. No fabricated results.
