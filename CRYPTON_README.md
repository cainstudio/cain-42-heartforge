# CRYPTON (CAIN-42 HEARTFORGE × RSI-X)

**CRYPTON: EXPERIMENTAL RESEARCH.**  
**AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. FULL RSI: NOT ESTABLISHED.**  
**REAL-WORLD CRYPTOGRAPHIC BREAK: NOT ESTABLISHED.**

CRYPTON is an authorized, reproducible cryptographic security research division inside HEARTFORGE. It implements toy/educational cryptanalysis experiments, post-quantum concept demos, hypothesis/counterexample recording, and a scoped RSI-X research-method improvement loop.

## Scope / safety
- Authorized targets only: toy ciphers, deliberately weakened constructions, tiny parameters, local synthetic data.
- No real private keys, no real encrypted communications, no production credentials, no unauthorized third-party systems.
- No production-security claims.

## What exists
- Runnable stdlib package: `crypton/`
- Experiment runner: `crypton_experiments/run_all.py`
- Evidence: `reports/crypton_genesis/`
- Proof/counterexample notes: `proofs/crypton/`
- Knowledge base + 10 opportunities: `data_crypton/knowledge_base.json`

## Quickstart
```bash
python3 tests/test_crypton_smoke.py
python3 crypton_experiments/run_all.py
python3 crypton/offline_verify.py --manifest reports/crypton_genesis/evidence_manifest_sha256.json --root .
```

## Key results (toy/authorized only)
See `CRYPTON_MATHEMATICAL_FINDINGS.md` and `reports/crypton_genesis/summary.json`.
