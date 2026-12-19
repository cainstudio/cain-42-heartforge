# CRYPTON Architecture

## Layout (integrated into HEARTFORGE)
- `crypton/` — runnable crypton package (math primitives, toy ciphers, cryptanalysis, pq lab, hypothesis engine, RSI-X research loop, benchmark, verifier).
- `crypton_experiments/run_all.py` — deterministic experiment runner producing JSON evidence.
- `reports/crypton_genesis/` — raw JSON results, summary, manifest verification.
- `proofs/crypton/` — structured counterexample/proof notes.
- `data_crypton/knowledge_base.json` — math/crypto knowledge map + 10 research opportunities.
- `CRYPTON_*.md` — roadmap, architecture, acceptance, threat model, experiments, limitations.

## Data flow
KNOWLEDGE BASE -> HYPOTHESIS -> ANALYSIS (DDT/LAT/stats/algebraic search) -> EXPERIMENT -> COUNTEREXAMPLE/EVIDENCE -> MANIFEST -> REPORT -> (SCOPED POLICY UPDATE)

## Interfaces
- HEARTFORGE: consumes verification/manifest style and benchmark discipline; can host crypton modules as research experiments.
- RSI-X: `crypton/rsix_research.py` implements a scoped adaptive-vs-random search-policy loop (research-method improvement experiment) with explicit metrics.

## Safety boundary
Authorized toy/synthetic targets only. No real-system attacks. No production-security claims.
