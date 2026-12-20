# CRYPTON V3 Preregistration (Frozen)

## Primary question
Can a newly invented candidate-generation strategy outperform the strongest existing V2 method (`cand_beam_ddt`) on authorized toy-SPN key-recovery under identical computational constraints?

## Hypotheses
- H1 (primary): `cand_diversity_beam` (beam + diversity-preserving local refinement + correct bit-score) achieves >=0.10 absolute higher final_test success_rate than `cand_beam_ddt` mean across preregistered seeds, with consistent direction in >=4/5 seeds.
- H0: No meaningful improvement over `cand_beam_ddt`.
- H2 (secondary): Simple DDT ranking alone (`cand_ddt_guided`) remains <= baseline_random_budget (replicates V2 negative finding).

## Frozen config
- Seeds: [10,11,12,13,14] (new, not V2 seeds)
- Budget: 2048 guesses/instance (equal for all methods)
- Splits per seed: train=12, validation=8, final_test=20 (new deterministic instances)
- Rounds: 2 (same toy family; V2 kept as historical baseline, not pooled)
- Methods: baseline_random_budget, cand_ddt_guided, cand_beam_ddt_v2baseline, cand_diversity_beam (new), ablation_beam_no_diversity
- Selection: max validation success_rate then min guesses_mean; final_test untouched until final evaluation.
- Primary metric: final_test success_rate mean over seeds. Secondary: guesses_mean, false_positive_rate, runtime.

## Minimum meaningful improvement
+0.10 absolute success_rate over `cand_beam_ddt_v2baseline` mean, direction consistent in >=4/5 seeds.

## Inconclusive/failure
CIs overlap heavily + inconsistent direction; or all methods near floor; or budget/protocol deviation.

## Integrity
No tuning on final_test. Any deviation documented. V2 results immutable baseline.
