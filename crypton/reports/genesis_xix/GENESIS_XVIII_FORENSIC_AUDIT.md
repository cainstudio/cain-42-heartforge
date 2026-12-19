# Genesis XVIII Forensic Audit

## Reconstructed metrics (from published summaries/raw-verified JSONL)
Genesis XVII: A_frozen 0.0444, B_evolving_inheritance 0.0611, C_evolving_no_inheritance 0.0833.
Genesis XVIII: A_frozen 0.0444, B_blind_inheritance 0.0556, C_adaptive_inheritance 0.0611, D_no_inheritance 0.0833, E_random_knowledge 0.1056.

## Key questions
- Random (0.1056) highest in XVIII but 3-seed pilot; likely seed variance / candidate sampling luck. Not proof random is superior.
- Adaptive (0.0611) matched XVII inheritance arm and was below no-inheritance (0.0833). Mechanism applied rules but did not improve outcomes.
- Compute: all arms evaluated 4 candidates/gen on same splits/seeds/budget (see scripts). Selection used validation only; final_test untouched for selection.
- Leakage: no final-test used for selection in scripts (selected by validation). 

## Hypotheses
H1 diversity restriction: plausible. H2 knowledge not useful: supported. H3 changes without benefit: supported. H4 DSL limited: supported. H5 compute overhead: partially (same candidate count). H6 selector rewards historical val: supported.
