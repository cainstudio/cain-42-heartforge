# Genesis XXI — TSP Heuristic Tournament (Toy Domain)

## Domain
Small synthetic TSP, n=8 points, 5 seeds. Optimal computed by brute force (ground truth). Authorized synthetic benchmark.

## Baselines
- nearest_neighbor
- random_tour

## DSL candidates
Constrained composition DSL (`crypton/tsp_dsl.py`): pick {nearest,farthest,random} × lookahead {none,2step} × start {0,centroid}. Plus mutations.

## Results (mean optimality gap, lower better; optimal hits out of 5)
- nearest+2step+start0: 0.0566 gap, 2/5 optimal
- nearest+2step+centroid: 0.0567 gap, 2/5 optimal
- nearest_neighbor baseline: 0.1177 gap, 0/5 optimal
- random_tour: 0.4842 gap

## Interpretation (honest)
- A composed DSL candidate (nearest+2step lookahead) beat plain nearest-neighbor on this tiny benchmark.
- This is NOT a novel mathematical invention (lookahead NN is a known heuristic family) and NOT a frontier result. Strong baselines (2-opt, LKH) not tested.
- Small n=8, 5 seeds only. No proof, no general claim.

## Verification
- Verifiers A/B: ok=true on raw JSONL.

## Reproduction
```bash
python3 crypton/run_genesis_xxi.py
python3 crypton/verify_raw_records.py crypton/reports/genesis_xxi/raw_records.jsonl
python3 crypton/verify_raw_records_b.py crypton/reports/genesis_xxi/raw_records.jsonl
```
