# CRYPTON Reproduction Guide

## Environment
- Python 3.14+ (stdlib only)
- CPU Linux

## Reproduce
```bash
cd /tmp/opencode/heartforge  # or repo root
python3 tests/test_crypton_smoke.py
python3 crypton_experiments/run_all.py
python3 crypton/offline_verify.py --manifest reports/crypton_genesis/evidence_manifest_sha256.json --root .
```

## Expected artifacts
- `reports/crypton_genesis/benchmark.json`
- `reports/crypton_genesis/cryptanalysis.json`
- `reports/crypton_genesis/pq_lab.json`
- `reports/crypton_genesis/hypotheses.json`
- `reports/crypton_genesis/rsix_research_loop.json`
- `reports/crypton_genesis/summary.json`
- `reports/crypton_genesis/evidence_manifest_sha256.json`
- `reports/crypton_genesis/manifest_verification.json`

## Notes
- Runs are deterministic given fixed seeds (see code/reports).
- The runner writes to `reports/` relative to repo root by design; in this published branch the reference artifacts are in `reports/crypton_genesis/`.
- Do not treat toy results as real-world breaks.
