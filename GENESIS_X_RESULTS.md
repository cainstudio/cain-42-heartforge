# GENESIS X Results

## Verified strict true-key baseline (V3 retrospective, independently reproduced)
- baseline_random_budget: TRUE_KEY 1% / ORACLE 5% / FP 4% / FAIL 95%
- cand_ddt_guided: TRUE_KEY 4% / ORACLE 7% / FP 3% / FAIL 93%
- cand_beam_ddt: TRUE_KEY 16% / ORACLE 31% / FP 15% / FAIL 69%
- cand_diversity_beam: TRUE_KEY 7% / ORACLE 16% / FP 9% / FAIL 84%
- ablation_no_diversity: TRUE_KEY 6% / ORACLE 19% / FP 13% / FAIL 81%

Source: `crypton/verify_v3_retrospective.py` output matches retrospective.

## Promotion engine
Implemented + tested (8 tests PASS). No strategy promoted this run (no new qualifying true-key evidence).

## Claims
No new algorithm beat beam_ddt. No first/second/third-order RSI demonstrated. No cross-domain transfer.
