# Preregistration — CRYPTON Toy-SPN Benchmark V2

## Primary question
Does DDT-guided candidate generation improve toy-SPN key-recovery performance under equal computational budgets?

## Target (authorized only)
Self-defined deliberately weakened 2-round 16-bit ToySPN instances (synthetic). NOT a real cipher.

## Primary outcome
Final-test success rate (key recovered within budget) per method, aggregated over seeds [0,1,2].

## Secondary outcomes
Mean guesses-to-success, false-positive rate, runtime, per-seed variability.

## Hypotheses
- H1: `cand_ddt_guided` or `cand_beam_ddt` achieves higher final-test success rate than `baseline_random_budget` under equal budget (2048 guesses/instance).
- H0: No meaningful difference vs baseline.

## Minimum practically meaningful improvement
>= 10 percentage points absolute improvement in mean final-test success rate over baseline, with non-overlapping or clearly separated uncertainty and consistent direction across >=2/3 seeds.

## Methods
- baseline_random_budget
- cand_ddt_guided
- cand_beam_ddt
- ablation_ddt_no_beam

## Controls
- Equal budget per instance (2048).
- Same frozen train/validation/final_test instances (deterministic by seed).
- Selection uses train+validation only; final_test untouched for selection.
- Ablation: DDT without beam (`ablation_ddt_no_beam`).

## Analysis
Report per-seed and aggregate means, 95% CIs (t-approx over seeds), guess counts, false positives, runtime. Conclusion: SUPPORTED / NOT SUPPORTED / INCONCLUSIVE.

## Limitations / bias risks
Toy cipher only, small n, heuristic DDT signal may be weak, no independent replication.
