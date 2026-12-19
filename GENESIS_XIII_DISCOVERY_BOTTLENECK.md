# GENESIS XIII Discovery Bottleneck

## Evidence-backed findings
- Local refinement is main contributor (causal ablation): no-refine 3-5% true-key, with refinement 10-13%, beam_ddt_reference 12%.
- DDT ranking adds little over random when refinement present (ddt+refine 13% vs random+refine 12%).
- Refinement-only reached 10% but did not exceed 12% reference.
- beam_ddt 16% (V3 original) vs 12% (ablation reference) is implementation difference, not same-method variance.

## Bottlenecks
- Candidate generation was a fixed list (no invention).
- No per-instance signal used to adapt search within budget.
- Budget allocation (seed count vs refinement depth) not explored systematically.
- Oracle-match FP rate high (up to 15%) confuses oracle-based scoring.

## Unknowns
- Whether a better refinement allocation or hillclimb policy beats 16% true-key under equal budget.
- Whether true-key feedback (impossible in real setting) vs oracle feedback matters here (toy setting has oracle).

## Status
Bottleneck analysis: PARTIALLY SUPPORTED.
