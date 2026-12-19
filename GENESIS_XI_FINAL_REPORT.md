# GENESIS XI Final Report

## Executive summary
Evidence was reconciled, verified locally, and published to `research/crypton-genesis-vii` on the verified HEARTFORGE repo. The 16% vs 12% beam_ddt discrepancy is explained by different implementations (not different data). Strict true-key baseline (V3 original, reconstructed): beam_ddt 16% (oracle 31%, FP 15%). Causal ablation suggests local refinement is main contributor; DDT ranking adds little over random in tested refinement variants (PARTIAL, not universal proof). Promotion/verifier/selector lifecycle demo executed. No 3-generation improvement experiment completed.

## Key results (strict true-key, V3 retrospective)
- baseline 1%, ddt_guided 4%, beam_ddt 16%, diversity_beam 7%, ablation_no_diversity 6%.

## Causal ablation (strict true-key)
- ddt ranking no refinement 5%, random no refinement 3%, refinement only 10%, random+refinement 12%, ddt+refinement 13%, beam_ddt_reference 12%.

## Limitations
- 16% vs 12% are different implementations (reconciled).
- No new winner over beam_ddt.
- No 3+ generation controlled improvement.
- No cross-domain transfer.
- No third-party replication.
- Toy 2-round 16-bit SPN only.

## Reproduction
See RESEARCH_EVIDENCE_INDEX.md section J.

## Status
AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. FULL RSI: NOT ESTABLISHED. SECOND-ORDER RSI: NOT ESTABLISHED. THIRD-ORDER RSI: NOT ESTABLISHED. CRYPTON: EXPERIMENTAL RESEARCH. REAL-WORLD CRYPTOGRAPHIC BREAK: NOT ESTABLISHED.
