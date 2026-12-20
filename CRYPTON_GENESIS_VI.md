# CRYPTON GENESIS VI (scoped)

**Branch:** research/crypton-genesis-vi  
**Base:** research/crypton-genesis-iv @ 2559047 (post-V2 audit)

## Delivered (real)
- V2 historical evidence reconciled: raw-record recalculation matches committed result.json (verifier PASS).
- Independent offline verifier: `crypton/verify_benchmark_v2.py` (recomputes aggregates from per-instance records + checks SHA256 manifest; does not trust reported aggregates).
- V2 negative findings preserved: DDT-guided underperformed random baseline in committed run; beam_ddt inconclusive.
- V3 preregistration/protocol/hypotheses: present (NOT EXECUTED).
- Strategy registry: minimal machine-readable registry + README (`crypton/research/strategy_registry/`).
- RSI-X roadmap: `crypton/RSIX_RESEARCH_ROADMAP.md`.

## Not demonstrated
- First/second/third-order RSI: NOT ESTABLISHED.
- New algorithm with validated improvement: NOT ESTABLISHED (V3 not executed).
- Cross-domain transfer (held-out): NOT ESTABLISHED (only small prior demo).
- Independent external replication: NOT COMPLETED.

## Status
AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. FULL RSI: NOT ESTABLISHED. CRYPTON: EXPERIMENTAL RESEARCH. REAL-WORLD CRYPTOGRAPHIC BREAK: NOT ESTABLISHED.
