# GENESIS XII Generation Results

See `crypton/reports/genesis_xii/results.json`.

## System A (Frozen, no inheritance)
- Gen1: random_ranking_no_refinement true_key_mean 0.03 (fixed)
- Gen2: ddt_ranking_no_refinement true_key_mean 0.05 (fixed)

## System B (Evolving, selector+inheritance)
- Gen1: cand_ddt_no_refine (0.05) -> REJECT (verifier ok)
- Gen2: cand_random_no_refine (0.03) -> REJECT (verifier ok)
- Gen3: cand_refine_only (0.10) -> REJECT (verifier ok; below baseline/threshold)

## Outcome
No promoted strategy. No measurable improvement over baseline. Evolving system mechanics executed (selection/verification/inheritance) but produced no winning discovery.
