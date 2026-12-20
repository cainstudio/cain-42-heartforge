# GENESIS VIII Mechanism Audit (based on V2/V3 evidence)

## Data
V2: 3 seeds, 10 final_test/seed, budget 2048. V3: 5 seeds, 20 final_test/seed, budget 2048. Same toy 2-round 16-bit SPN family.

## Observations
| Method | V2 mean | V3 mean |
|---|---:|---:|
| baseline_random_budget | 0.1333 | 0.05 |
| cand_ddt_guided (ranking only) | 0.0333 | 0.07 |
| cand_beam_ddt (ranking+beam+local refinement) | 0.30 | 0.31 |
| ablation (weaker ranking / no-diversity variant) | 0.2333 | 0.19 |
| cand_diversity_beam (new, V3) | n/a | 0.16 |

## Causal interpretation (provisional)
- **Ranking alone is not the driver**: ddt_guided <=/near random in both V2 and V3.
- **Local refinement/beam neighborhood search is plausible driver**: beam_ddt remains clearly above baseline and above ddt_guided with tight V3 CI.
- **Diversity penalty harmed performance** in tested form: diversity_beam (0.16) < ablation_no_diversity (0.19) < beam_ddt (0.31).
- **Not yet isolated**: ranking vs local-refinement contribution inside beam_ddt (need refinement-only ablation).

## Required next ablation
Implement refinement-only (no DDT ranking) and ranking+refinement with shuffled ranking to isolate components.

## Status
Mechanism: HYPOTHESIS SUPPORTED BY OBSERVATION, NOT PROVEN. No causal proof.
