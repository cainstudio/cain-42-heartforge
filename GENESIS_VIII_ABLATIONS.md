# GENESIS VIII Ablations

## Completed
- V3 ablation_no_diversity vs cand_diversity_beam: diversity penalty degraded performance (0.16 vs 0.19).
- V3 cand_ddt_guided vs baseline: ranking alone near/below useful threshold.
- V2/V3 beam_ddt vs ddt_guided: beam+refinement much stronger than ranking alone.

## Missing (required for causal claim)
- refinement_only (no DDT ranking)
- beam_ddt with random ranking (ranking ablation inside beam)
- beam_ddt without local refinement (true no-refinement ablation)
- strict TRUE_KEY_SUCCESS vs ORACLE_MATCH breakdown per method

## Status
Ablations: PARTIAL. Causal attribution: NOT ESTABLISHED.
