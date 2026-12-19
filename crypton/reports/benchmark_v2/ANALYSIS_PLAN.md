# Analysis Plan

Primary: compare final_test success_rate mean over seeds (baseline_random_budget vs cand_ddt_guided vs cand_beam_ddt).  
Secondary: guesses_mean, false_positive_rate, runtime.  
Ablation: cand_beam_ddt vs ablation_ddt_no_beam.  
Uncertainty: per-seed values + 95% t-approx CI over seeds (n=3, small-sample).  
Decision:
- SUPPORTED if primary candidate beats baseline by >=10pp mean and direction holds in >=2/3 seeds.
- NOT SUPPORTED if no candidate meets threshold or baseline is equal/better.
- INCONCLUSIVE if differences are small/noisy or CIs overlap heavily.
