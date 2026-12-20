# GENESIS X Promotion Verification

## Independent check
`promotion_verifier.verify_decision()` recomputes expected decision from strategy+evidence+criteria without importing promotion engine.

## Rules enforced
- Missing evidence => INCONCLUSIVE
- manifest/tests/independent_verifier_ok false => BLOCKED
- equal_compute false => BLOCKED
- metric_type != TRUE_KEY_SUCCESS => BLOCKED (oracle-match cannot qualify)
- rejected/superseded => BLOCKED
- threshold+direction met => PROMOTE
- clearly failing with sufficient seeds => REJECT

## Tamper test
Decision PROMOTE with later-tampered evidence fails verification and is not applied (test passes).
