# NEGATIVE_FINDINGS — V2

1. **DDT-guided (no beam) underperformed random baseline.** Mean 0.0333 vs 0.1333. The simple delta-ranking heuristic misdirected budget.
2. **No robust winner.** Beam DDT had highest mean but small-sample CIs overlap; evidence is exploratory.
3. **False positives occurred** in 16-bit toy space (equivalent/colliding keys under oracle) — metric needs explicit handling.
4. **Reported-number discrepancy detected.** An external summary claimed 0.300/0.300/0.300/0.233; actual committed results are 0.1333/0.0333/0.3000/0.2333. This was caught by recalculation.
5. **Ablation naming/semantics mismatch.** `ablation_ddt_no_beam` is implemented as ddt_guided with top-1 delta (weaker ranking), not a beamless version of beam_ddt. V3 must separate "ranking ablation" from "beam ablation".
6. **Beam score bug was fixed pre-execution package** (`bin().count('0')` -> `16-bit_count(xor)`); regression test added. Original smoke test did not catch it.
7. **Small evaluation set** (30 final-test instances total) limits statistical power.

All negative findings preserved as evidence.
