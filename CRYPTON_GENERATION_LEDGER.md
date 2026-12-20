# CRYPTON Generation Ledger (Genesis IV)

Machine-readable source: `reports/crypton_genesis_iv/genesis_iv_results.json`

## Summary
- Seeds: 0,1,2
- Generations: G0-G5 (6)
- Budget per generation: 6 candidates
- Metric: sampled differential bias factor (n_samples=4096)
- Domains: SPN (primary), Feistel (transfer)

## Aggregate (overall best bias factor mean across seeds)
- random: 378.67
- adaptive_memory: 4149.33
- ablation_no_memory: 6378.67

## Aggregate (last-gen minus gen0 best, mean)
- random: +26.67
- adaptive_memory: +490.67
- ablation_no_memory: +389.33

## Transfer (SPN->Feistel, mean)
- direct_minus_no_transfer: +6954.67
- adapted_minus_no_transfer: +6954.67

## Notes
Negative finding: adaptive_memory did not beat ablation_no_memory on overall best. High variance across seeds.
