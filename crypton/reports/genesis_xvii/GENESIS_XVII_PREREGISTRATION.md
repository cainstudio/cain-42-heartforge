# GENESIS XVII Preregistration (Pilot)

## Status
Preregistered before execution. 3 seeds (pilot; 5 not used due to compute/time). 

## Primary hypothesis
H1: Arm B (evolving with inheritance) achieves higher mean TRUE_KEY_SUCCESS on untouched final-test instances than Arm C (evolving without inheritance) under matched compute.

## Secondary
H2: Arm B differs from Arm A (frozen) on final-test. 
H3: Inheritance changes future candidate proposals (mechanical). 

## Benchmark
- Authorized toy SPN, make_split_v3, rounds=2.
- 3 generations, 3 independent seeds [10,11,12].
- Per seed: train=8, validation=6, final_test=20 (untouched).
- Budget 2048 guesses/instance.

## DSL (frozen)
seed_source {random,ddt_ranked}, seed_frac {0.01,0.02,0.05,0.1}, refine_top {4,8,12,16}, refine_mode {local_xor_delta,none}. Structural hash = sha256 of 4 fields.

## Arms (matched)
- A Frozen: fixed best-known config (random,0.02,12,local_xor_delta) all generations; no inheritance.
- B Evolving+Inheritance: generates 4 candidates/gen, evaluates on train+val, selects best by validation TRUE_KEY_SUCCESS; inherits best verified config into next-gen evidence; same budget (4 candidates/gen evaluated on same splits).
- C Evolving-NoInheritance: same as B but no inherited evidence passed between generations (evidence reset each gen).

## Metrics
Primary: TRUE_KEY_SUCCESS on final_test (mean over seeds). Secondary: oracle_match, false_positive, failure, compute (candidates evaluated), novelty/duplicate rate.

## Promotion/verified discovery
A candidate is "verified discovery" only if: structurally distinct, improves over frozen baseline on validation AND final_test mean, and passes A+B raw-record verification. Otherwise not claimed.

## Analysis
Report per-arm per-generation per-seed means; compare B vs C and B vs A. Pilot: descriptive + direction, not definitive.

## Failure conditions
No candidate beats baseline; inheritance does not improve over C; verifiers disagree; raw records missing.

## No protocol change after final-test results.
