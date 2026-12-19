# Analysis Plan

## Primary comparison
Compare final_test success_rate mean-over-seeds for each DDT-guided method vs baseline_random_budget.

## Statistics
- Per-method per-seed success_rate reported.
- Mean and 95% CI over seeds (t-approx, small n).
- No p-hacking / no post-hoc seed addition.

## Decision rule
- SUPPORTED: preregistered minimum improvement met (>=0.10 absolute over baseline mean, consistent direction >=2/3 seeds).
- NOT SUPPORTED: no method meets improvement threshold or baseline is equal/better.
- INCONCLUSIVE: high overlap/variance or all methods near floor.
- NOT TESTED: execution blocked/failed.

## Reporting
Report all methods including failures/ablation. Do not suppress negative results.
