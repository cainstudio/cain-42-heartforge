# GENESIS XII Independent Forensic Audit

## Audited commit / environment
- Reported Genesis XII commit: 2645cf09f44d00ffd51615305b84a6fc241150bf
- HEAD at audit start: 2645cf09f44d00ffd51615305b84a6fc241150bf
- Remote at audit start: 2645cf09f44d00ffd51615305b84a6fc241150bf
- Match: YES

## 1) Did the three-generation lifecycle genuinely execute?
**PARTIALLY SUPPORTED.** Code (`crypton/run_genesis_xii.py`) loops 3 generations and for each performs: select_candidates(), eval_method() (real benchmark runs over 5 seeds), evidence_for(), decide_promotion(), verify_decision(), apply_decision(), records state. Numeric reproduction matches exactly. However: no raw per-instance records saved; evidence booleans hardcoded; lifecycle is a scripted loop over a fixed candidate list, not autonomous invention.

## 2) Did inheritance actually change subsequent selection?
**PARTIALLY SUPPORTED (mechanical).** After Gen1 cand_ddt_no_refine became REJECTED and was excluded from Gen2 selection; same for Gen2->Gen3. Selector reads registry status. Tried-list also prevents reselection. No positive inherited discovery changed selection.

## 3) Did the verifier independently reconstruct the evidence or only validate the decision logic?
**Decision-rule verification only (Category A).** `verify_decision()` recomputes decision from the same evidence summary. It does NOT recalculate metrics from raw per-instance records (B), is not an independent implementation (C), and is not external replication (D). It accepts hardcoded `manifest_verified/tests_passed/independent_verifier_ok=True`.

## 4) Were all reported metrics independently reproduced?
**PARTIALLY SUPPORTED.** Clean-copy rerun reproduced numeric results exactly (baseline 0.12; gen1 0.05 REJECT; gen2 0.03 REJECT; gen3 0.10 REJECT). Bit-identical hash differed due to timestamps.

## 5) Was the experiment comparison fair?
**NOT ESTABLISHED / INCONCLUSIVE.** Frozen control has 2 generations, evolving 3 (prereg mismatch). Frozen used different fixed methods than evolving. Baseline reference (beam_ddt_reference 0.12) is a different implementation than V3 original beam_ddt (16%). Equal seeds/budget per eval call, but overall comparison design is mismatched.

## 6) Was the candidate-generation process autonomous?
**FAILED.** Fixed predetermined candidate list. No new strategy generation.

## 7) Did any candidate produce a verified improvement?
**FAILED.** All rejected (0.05, 0.03, 0.10 vs baseline 0.12).

## 8) Strongest scientifically defensible Genesis XII achievement
Executable, reproducible (numeric) lifecycle demo where selector/verifier/registry mechanics run end-to-end and rejected candidates are excluded in subsequent selections.

## 9) Unsupported claims
- Independent raw-data/implementation/external verification.
- Fair frozen-vs-evolving 3-generation comparison.
- Autonomous strategy invention.
- Generational improvement.
- Second/third-order RSI, cross-domain transfer.

## 10) Most important engineering gap to close next
Make the verifier recompute metrics from raw per-instance records (and save raw records), then run a preregistered 3-generation frozen-vs-evolving experiment with matched controls and a real candidate-generation step.

## Claim classifications
- A. Three-generation lifecycle execution: PARTIALLY SUPPORTED
- B. Real selector execution: PARTIALLY SUPPORTED
- C. Registry state changes: ESTABLISHED
- D. Rejected-strategy exclusion: ESTABLISHED
- E. Inheritance affecting subsequent selection: PARTIALLY SUPPORTED (mechanical exclusion only)
- F. Correct promotion/rejection decisions: PARTIALLY SUPPORTED (rule-consistent; evidence inputs hardcoded)
- G. Independent raw-data verification: NOT ESTABLISHED
- H. Independent implementation verification: NOT ESTABLISHED
- I. Equal-compute experimental comparison: INCONCLUSIVE
- J. Actual autonomous strategy invention: FAILED
- K. Measured generational improvement: FAILED
- L. Second-order RSI: NOT ESTABLISHED
- M. Third-order RSI: NOT ESTABLISHED
- N. Cross-domain transfer: NOT TESTED
