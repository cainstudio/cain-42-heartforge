# RSI-X Research Roadmap (Post-V2)

## Current evidence
- V2 (toy 2-round 16-bit SPN, 3 seeds, 10 final-test/seed, budget 2048): beam_ddt 0.30, ablation 0.233, random 0.133, ddt_guided 0.033. INCONCLUSIVE/weak exploratory signal.
- Negative: DDT ranking alone worse than random. Small n, CI overlap.

## Next (G2)
1. Implement `cand_diversity_beam` + ablation; freeze V3 protocol (done: preregistration).
2. Run V3 with 5 seeds, 20 final-test instances/seed, paired per-instance analysis.
3. Add paired bootstrap/sign test in analysis script.
4. Track FP separately (true-key success vs oracle-match).

## G3-G4 (only after V2/V3 evidence)
- Strategy selection policy: choose next candidate by validation + cost + diversity (not final_test).
- Transfer test: apply best search operator to different authorized toy family (e.g. Feistel or 3-round SPN) with held-out domain.
- Second-order: measure if strategy-selection policy improves over fixed selection across generations.

## Gates for claims
- First-order improvement: >= preregistered threshold on frozen final_test, multi-seed, equal budget.
- Second-order: strategy-selection method beats fixed selection on unseen task family.
- Third-order: not attempted until second-order reproducibly demonstrated.

## Non-claims
AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. FULL RSI: NOT ESTABLISHED. SECOND-ORDER RSI: NOT ESTABLISHED.
