# V3 Research Hypotheses

## H-V3-01 (primary)
A diversity-preserving beam (penalize near-duplicate key candidates; maintain local refinement) improves toy-SPN key recovery over V2 beam under equal budget.
- Rationale: V2 beam_ddt outperformed baseline/ablation but DDT ranking alone hurt; gain likely from local refinement + candidate coverage.
- Predicted advantage: +0.10 success_rate mean.
- Falsifier: no improvement or worse than beam_ddt_v2baseline across 5 seeds.

## H-V3-02
DDT ranking alone is harmful/neutral for this toy setup (replication of V2 negative finding).
- Falsifier: ddt_guided >= baseline in >=4/5 seeds.

## H-V3-03
False positives are non-negligible in 16-bit key/block toy space and must be reported separately from true success.
- Measure: FP rate per method; ensure "success" can be reported as strict (true key) and oracle-match.

## H-V3-04
More seeds/instances reduce uncertainty enough to distinguish beam from ablation.
- Measure: CI width and paired differences.
