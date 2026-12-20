# RSI Policy Selection v2 Result

Verdict: **NULL / NOT SUPPORTED** (predeclared threshold not met). AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.

## Outcome (sealed holdout, equal holdout budget 2048, 5 seeds)
- G0 frozen: 0.07 true-key mean
- G1 policy-selected (train-split meta-selection): 0.11 (+0.04 vs G0) — below preregistered +0.10 threshold; NOT SUPPORTED
- G1 random control: 0.10
- G2 frozen (new seed block): 0.12
- G2 inherited selected policy: 0.16 (+0.04 vs G2 frozen)
- G2 reselected: 0.13
- G2 random: 0.11

## Interpretation
Positive but below-threshold signal for policy-selection improver; inheritance signal also positive but below threshold. NOT sufficient for higher-order RSI claim. Small sample, toy domain, fixed small policy set. No independent external replication.

## Integrity
Preregistered before execution. 700 raw records. Independent recompute verification PASS (`reports/rsi_policy_selection_v2/verification.json`). CAIN-42 auth ALLOW. Synthetic only.
