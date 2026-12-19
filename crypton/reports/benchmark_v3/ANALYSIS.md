# V3 Analysis

## Aggregate final_test (5 seeds, 20 instances/seed, budget 2048)

- baseline_random_budget: mean_success=0.0500 per_seed=[0.0, 0.1, 0.0, 0.15, 0.0] ci95={'mean': 0.05, 'lo': -0.021530720673008735, 'hi': 0.12153072067300874, 'n': 5} fp=0.0400 guesses=1954.4
- cand_ddt_guided: mean_success=0.0700 per_seed=[0.05, 0.1, 0.0, 0.15, 0.05] ci95={'mean': 0.06999999999999999, 'lo': 0.012330089301265598, 'hi': 0.1276699106987344, 'n': 5} fp=0.0300 guesses=1970.5
- cand_beam_ddt: mean_success=0.3100 per_seed=[0.35, 0.3, 0.3, 0.3, 0.3] ci95={'mean': 0.30999999999999994, 'lo': 0.28737999999999997, 'hi': 0.3326199999999999, 'n': 5} fp=0.1500 guesses=1731.3
- cand_diversity_beam: mean_success=0.1600 per_seed=[0.2, 0.2, 0.0, 0.25, 0.15] ci95={'mean': 0.16, 'lo': 0.06270770122974788, 'hi': 0.2572922987702521, 'n': 5} fp=0.0900 guesses=1866.1
- ablation_no_diversity: mean_success=0.1900 per_seed=[0.2, 0.1, 0.25, 0.15, 0.25] ci95={'mean': 0.19, 'lo': 0.12405193406929965, 'hi': 0.25594806593070035, 'n': 5} fp=0.1300 guesses=1817.2

## Pre-registered criterion
Meaningful improvement: >=10pp mean success over cand_beam_ddt on final_test, consistent in >=4/5 seeds, FP <=5% absolute increase.

## Conclusion
Toy 2-round 16-bit SPN only. No real cryptographic break. See raw result.json for per-instance records.
