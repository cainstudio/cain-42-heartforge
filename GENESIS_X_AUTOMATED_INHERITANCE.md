# GENESIS X Automated Inheritance

## Components
- `crypton/promotion_engine.py` — decides PROMOTE/REJECT/INCONCLUSIVE/BLOCKED from evidence+criteria; applies only with verifier approval.
- `crypton/promotion_verifier.py` — independent recomputation; blocks tampered/mismatched decisions.
- `crypton/experiment_selector.py` — consumes registry; excludes REJECTED/SUPERSEDED; prioritizes PROMOTED/VERIFIED.
- `tests/test_promotion_engine.py` — covers qualifying promotion, failed rejection, inconclusive, missing evidence, tampered evidence, oracle-only blocked, rejected cannot re-enter, selector consumes registry.

## Integration status
Engine/verifier/selector are implemented and tested. Integration into a full autonomous generation loop: PARTIAL (components callable; no autonomous scheduler loop executed).
