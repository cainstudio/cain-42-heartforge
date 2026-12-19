# Analysis (Toy-SPN Benchmark V2)

## Aggregate (final_test, 3 seeds, budget=2048)

- baseline_random_budget: mean_success=0.1333 per_seed=[0.1, 0.2, 0.1] ci95={'mean': 0.13333333333333333, 'lo': 0.05793333333333332, 'hi': 0.20873333333333333, 'n': 3}
- cand_ddt_guided: mean_success=0.0333 per_seed=[0.0, 0.1, 0.0] ci95={'mean': 0.03333333333333333, 'lo': -0.042066666666666676, 'hi': 0.10873333333333335, 'n': 3}
- cand_beam_ddt: mean_success=0.3000 per_seed=[0.4, 0.3, 0.2] ci95={'mean': 0.3, 'lo': 0.16940336910930662, 'hi': 0.43059663089069333, 'n': 3}
- ablation_ddt_no_beam: mean_success=0.2333 per_seed=[0.3, 0.3, 0.1] ci95={'mean': 0.2333333333333333, 'lo': 0.08253333333333332, 'hi': 0.3841333333333333, 'n': 3}

## Conclusion
See result.json. Toy synthetic 2-round 16-bit SPN only; not real cryptographic security.
