# Reproducibility

## Environment
- Python 3 (stdlib only; no external dependencies)
- CPU, single machine
- OS recorded in `reports/env.json`

## Commands

```bash
# from repo root
python3 tests/test_smoke.py
python3 experiments/run_all.py
```

## Determinism
- Randomized components use fixed seeds (`seed=0` / `seed=42` / `seed=123` as recorded in code/reports).
- Toy cipher analyses are deterministic/exhaustive.

## Evidence verification

```bash
python3 - <<'PY'
from crypton.verify import build_manifest, verify_manifest
from pathlib import Path
import json
root=Path('.')
m=json.load(open('manifests/evidence_manifest_sha256.json'))
print(verify_manifest(m, root))
PY
```

## Artifacts
- `reports/*.json` — machine-readable results
- `manifests/evidence_manifest_sha256.json` — SHA256 file manifest
- `proofs/*.md` — structured proof/counterexample notes

## Scope note
Reproduction confirms the reported toy-domain computations ran as recorded. It does **not** validate claims beyond the toy/authorized scope.
