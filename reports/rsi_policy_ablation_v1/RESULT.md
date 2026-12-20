# RSI Policy Ablation v1 Result (bounded toy SPN)

Verdict: **NULL / NOT SUPPORTED** (predeclared rule not met). AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.

## Primary outcome (sealed holdout, equal budget 2048, 5 seeds)
- G0 frozen baseline true-key mean: 0.11
- G1 adapted policy (train-feedback derived) mean: 0.09 (delta -0.02)
- G1 random-policy control mean: 0.13
- Decision: NOT SUPPORTED (needed B >= A+0.10 and >=4/5 seeds)

## Multi-generation inheritance observation (new sealed holdout block)
- G2 frozen (new holdout) mean: 0.10
- G2 inherited Gen1 policy mean: 0.08 (delta -0.02)
- G2 relearned policy mean: 0.12
- G2 random control mean: 0.10
Observation: inherited adapted policy did not help; relearned performed slightly better than frozen on this small sample but below preregistered support threshold and confounded.

## Interpretation (honest)
- The tested "improver" policy adaptation (train-feedback delta reordering) did **not** improve sealed-holdout performance and did **not** show beneficial inheritance.
- This is a falsified bounded hypothesis / null result. It does not prove RSI absent; it shows this mechanism did not produce second-order improvement under these controls.
- Limitations: toy 16-bit SPN, small sample, simple adaptation, confounds possible.

## Integrity
- Preregistration committed before execution (`PREREGISTRATION.md`).
- Raw per-instance records: `raw_records.json` (700 records).
- Independent recompute verifier: `python3 evolution_viii/verify_rsi_policy_ablation_v1.py --dir reports/rsi_policy_ablation_v1` PASS.
- Authorization gate: ALLOW recorded. Synthetic only.
