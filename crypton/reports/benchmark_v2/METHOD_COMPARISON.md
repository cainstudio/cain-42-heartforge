# METHOD_COMPARISON — V2

## Final-test (actual committed results)
| Method | Mean success | Seeds | CI95 | Mean guesses | FP mean | Runtime mean s |
|---|---:|---:|---:|---:|---:|---:|
| baseline_random_budget | 0.1333 | [0.1,0.2,0.1] | [0.0579,0.2087] | 1823.1 | 0.0667 | 0.214 |
| cand_ddt_guided | 0.0333 | [0.0,0.1,0.0] | [-0.0421,0.1087] | 2014.5 | 0.0000 | 0.243 |
| cand_beam_ddt | 0.3000 | [0.4,0.3,0.2] | [0.1694,0.4306] | 1629.3 | 0.1333 | 0.246 |
| ablation_ddt_no_beam | 0.2333 | [0.3,0.3,0.1] | [0.0825,0.3841] | 1875.9 | 0.0333 | 0.230 |

## Pairwise (qualitative)
- beam_ddt vs baseline: +0.1667 mean, direction 3/3 seeds, but CIs overlap.
- ddt_guided vs baseline: -0.1000 mean (worse), 2/3 seeds worse or equal.
- beam_ddt vs ablation: +0.0667 mean, direction 2/3 seeds.
- ablation vs ddt_guided: +0.2000 mean.

## What the ablation suggests
The beam/local-refinement component appears more important than the simple DDT delta ranking. The ranking alone (`cand_ddt_guided`) hurt performance. This is a hypothesis, not proof.

## Statistical caution
Only 3 seeds; 10 instances/seed. Use paired per-instance sign test / bootstrap in V3 for stronger inference.
