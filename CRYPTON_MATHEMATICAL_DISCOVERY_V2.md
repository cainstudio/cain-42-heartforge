# CRYPTON Mathematical Discovery V2 (Scoped)

## Implemented
- Sampled differential-bias estimator for toy SPN/Feistel (`crypton/genesis_iv.py`).
- Multi-seed G0-G5 search-policy comparison with predeclared primary outcome.
- Cross-domain transfer test (SPN differential -> Feistel differential) with no-transfer and random-transfer controls.
- Machine-readable generation ledger (`reports/crypton_genesis_iv/genesis_iv_results.json`).

## Not implemented (blocked/limited)
- Machine-checkable proof backend (Lean/Z3) not integrated (not installed; resource/compatibility not validated).
- Automated conjecture-to-theorem pipeline: NOT ESTABLISHED.
- New mathematical theorem discovery: NOT ESTABLISHED.

## Honest status
Mathematical discovery capability: **PARTIAL / EXPERIMENTAL** (toy search + counterexample-style evidence; no proven new theorem).
