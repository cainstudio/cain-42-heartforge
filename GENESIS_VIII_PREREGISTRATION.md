# GENESIS VIII Preregistration (Draft)

## Primary question
Does a refinement-first local search (RFLS, no DDT ranking) outperform cand_beam_ddt on TRUE_KEY_SUCCESS under equal budget?

## Methods
- baseline_random_budget
- cand_beam_ddt (V2/V3 reference)
- cand_ddt_guided (ranking-only control)
- cand_rfls (new)
- ablation_rfls_no_diversity

## Config (proposed)
- seeds: [20,21,22,23,24]
- budget: 2048 guesses/instance
- splits: train=12,val=8,final_test=20
- rounds=2 toy SPN
- primary metric: TRUE_KEY_SUCCESS rate
- secondary: oracle_match_rate, false_positive_rate, guesses_mean, runtime

## Pass criterion
RFLS mean TRUE_KEY_SUCCESS >= beam_ddt mean + 0.10 and >=4/5 seeds direction.

## Status
DRAFT - not executed.
