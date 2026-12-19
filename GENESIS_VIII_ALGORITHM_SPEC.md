# GENESIS VIII Algorithm Spec (proposed)

## Status
NOT IMPLEMENTED/NOT EXECUTED (spec only). Based on V3 negative result.

## Candidate: Refinement-First Local Search (RFLS)
- Remove DDT ranking dependency (ranking alone failed).
- Use bit-score-guided local hillclimb from diverse random seeds.
- Budget split: 20% diverse seeds, 80% local refinement.
- Diversity: min Hamming distance between seeds.
- Strict metric: TRUE_KEY_SUCCESS primary.

## Rationale
V3 suggests local refinement/beam neighborhood matters; DDT ranking does not. RFLS isolates refinement.

## Required before execution
- Implement + unit tests.
- Add to preregistered benchmark with ablations.
- Freeze config; run 5 seeds x 20 final_test.
