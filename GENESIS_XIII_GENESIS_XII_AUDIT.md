# GENESIS XIII — Genesis XII Audit

## Verified starting point
- Reported commit: 2645cf09f44d00ffd51615305b84a6fc241150bf (present in history).
- Genesis XII artifacts: `GENESIS_XII_PREREGISTRATION.md`, `crypton/reports/genesis_xii/results.json`, `crypton/run_genesis_xii.py`.

## Discrepancies found
1. **Frozen baseline had 2 generations, evolving had 3** (prereg said 3). Cause: `FROZEN_METHODS` list contained 2 entries while evolving loop ran 3. Prereg/implementation mismatch.
2. **Frozen control not consistently compared to beam_ddt_reference**: frozen evaluated random_no_refine/ddt_no_refine; baseline reference reported separately as beam_ddt_reference 0.12. Not a clean paired control.
3. **Same seeds/budget/scoring** were used within the script (SEEDS=[10,11,12,13,14], BUDGET=2048, TRUE_KEY_SUCCESS). OK.
4. **Selector changed choice only by excluding rejected candidates** from a predetermined list. It did not invent new strategies.
5. **No new strategy generation**; candidates were a fixed list.
6. **Results reconstructable** from script + causal ablation functions (deterministic). Raw per-instance records not stored per generation (aggregates only) — limitation.

## Status
Audit: ESTABLISHED. Historical Genesis XII preserved unchanged.
