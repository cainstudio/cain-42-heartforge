# Preregistration — CRYPTON Toy-SPN Benchmark V2

## Primary question
Does DDT-guided candidate generation improve toy-SPN key-recovery performance under equal computational budgets?

## Target (authorized)
Self-defined deliberately weakened 2-round 16-bit ToySPN instances (synthetic). NOT real crypto.

## Primary hypothesis (H1)
At least one DDT-guided method (`cand_ddt_guided` or `cand_beam_ddt`) achieves higher final-test success rate than `baseline_random_budget` under equal per-instance budget, averaged over preregistered seeds.

## Null hypothesis (H0)
No DDT-guided method achieves meaningfully higher final-test success rate than baseline under equal budget.

## Preregistered configuration
- Seeds: [0, 1, 2]
- Budget: 2048 guesses per instance
- Splits (per seed): train=8, validation=6, final_test=10
- Rounds: 2
- Methods: baseline_random_budget, cand_ddt_guided, cand_beam_ddt, ablation_ddt_no_beam
- Selection rule: max validation success_rate then min guesses_mean (final_test NOT used for selection)

## Primary outcome metric
Final-test success_rate (mean over seeds), with 95% CI (t-approx over seeds).

## Secondary metrics
- guesses_mean
- false_positive_rate
- runtime_seconds
- per-seed variability
- ablation comparison (beam vs no-beam)

## Minimum practically meaningful improvement
>= 0.10 absolute success-rate improvement over baseline on final_test mean across seeds, with non-overlapping or clearly separated CI and consistent direction across >=2/3 seeds.

## Inconclusive conditions
- CIs overlap heavily and per-seed direction inconsistent.
- All methods near-zero success.
- Differences smaller than seed variability.

## Failure conditions
- Any method uses final_test for selection/tuning.
- Unequal budgets.
- Non-deterministic instance generation for same seed/config.
- Missing per-instance records or manifest mismatch.
