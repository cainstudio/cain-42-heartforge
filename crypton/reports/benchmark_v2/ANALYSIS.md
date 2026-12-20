# Analysis — CRYPTON Toy-SPN Benchmark V2

## Question
Does DDT-guided candidate generation improve toy-SPN key-recovery performance under equal computational budgets?

## Setup (as preregistered)
- Target: self-defined deliberately weakened 2-round 16-bit ToySPN (authorized synthetic/educational only; NOT real crypto).
- Seeds: [0,1,2]; budget: 2048 key-check guesses/instance (equal); splits: train=8, val=6, final_test=10.
- Selection rule: max validation success_rate then min guesses_mean; final_test NOT used for selection.
- Methods: baseline_random_budget, cand_ddt_guided, cand_beam_ddt, ablation_ddt_no_beam.

## Final-test aggregate (3 seeds, 10 instances/seed)
- baseline_random_budget: mean=0.1333 per_seed=[0.1, 0.2, 0.1] CI95=[0.0579,0.2087] guesses_mean=1823.1 fp_mean=0.0667 runtime_mean_s=0.214
- cand_ddt_guided: mean=0.0333 per_seed=[0.0, 0.1, 0.0] CI95=[-0.0421,0.1087] guesses_mean=2014.5 fp_mean=0.0000 runtime_mean_s=0.243
- cand_beam_ddt: mean=0.3000 per_seed=[0.4, 0.3, 0.2] CI95=[0.1694,0.4306] guesses_mean=1629.3 fp_mean=0.1333 runtime_mean_s=0.246
- ablation_ddt_no_beam: mean=0.2333 per_seed=[0.3, 0.3, 0.1] CI95=[0.0825,0.3841] guesses_mean=1875.9 fp_mean=0.0333 runtime_mean_s=0.230

## Interpretation
- `cand_beam_ddt` had the highest mean success rate (0.30) vs baseline (0.133) in this small run, with lower mean guesses. Direction was consistent across all 3 seeds.
- `ablation_ddt_no_beam` (0.233) was between beam and baseline, suggesting beam/local-search component contributed in this toy setup.
- `cand_ddt_guided` (0.033) performed worse than random baseline — the simple delta-ranking heuristic alone was not helpful and may have misdirected search under this budget.
- Sample is small (3 seeds x 10 instances). Confidence intervals are wide and overlap (baseline CI overlaps ablation; beam CI overlaps ablation). No formal hypothesis test was preregistered beyond the stated decision rule.

## Conclusion (preregistered decision rule)
- **Primary hypothesis (cand_beam_ddt > baseline by >=0.10 absolute, consistent across >=2/3 seeds):** the observed mean difference is +0.1667 and direction held in 3/3 seeds, but evidence is small-sample/exploratory and CIs overlap with ablation.
- **Overall statistical conclusion:** **INCONCLUSIVE / weak exploratory signal** (not confirmatory). The DDT-guided-without-beam variant is **NOT SUPPORTED** (worse than baseline). Beam variant shows a promising toy signal requiring larger seeded replication and independent re-run.

## Failure cases / notes
- cand_ddt_guided failed on nearly all final-test instances (0/10,1/10,0/10) — negative result preserved.
- False positives observed for baseline/beam/ablation (key-collision/equivalent-key possibility in 16-bit toy space) — tracked.
- Toy 2-round 16-bit SPN only; no generalization claim.
