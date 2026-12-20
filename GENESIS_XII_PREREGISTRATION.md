# GENESIS XII Preregistration

## Question
Does an evolving selector+inheritance system produce better next-experiment choices than a frozen no-inheritance system under equal compute on the authorized toy SPN benchmark?

## Systems
- A Frozen: fixed method list, no inheritance/selector adaptation.
- B Evolving: selector consumes registry; promotion/verifier decide; rejected strategies excluded from next selection.

## Protocol
- 3 generations, same seeds [10,11,12,13,14], budget 2048, make_split_v3.
- Primary metric: TRUE_KEY_SUCCESS mean.
- Baseline reference: beam_ddt_reference (12% in causal ablation).
- Criteria: improvement >=0.05 and per-seed direction >=4/5 for promotion.
- Equal compute: each system evaluates same count of candidate methods per generation (1).

## Outcome rules
- Improvement claim requires promoted strategy > baseline by threshold with verifier approval.
- No claim if all rejected/inconclusive.
