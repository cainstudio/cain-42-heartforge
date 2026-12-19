# Reproduce

## Preconditions
- Python 3.14+ (stdlib only). No GPU/ML deps needed.
- Ensure no protected baseline process is active and memory is available.

## Smoke (cheap)
```bash
cd /tmp/opencode/heartforge
python3 -m pytest -q tests/test_crypton_smoke.py tests/test_crypton_benchmark_v2.py
```

## Full preregistered run
```bash
cd /tmp/opencode/heartforge
python3 -m crypton.benchmark_v2
```
Writes: `crypton/reports/benchmark_v2/result.json` and `manifest_sha256.json`.

## Verify manifest
```bash
cd /tmp/opencode/heartforge
python3 - <<'PY'
import json,hashlib
from pathlib import Path
d=Path('crypton/reports/benchmark_v2')
m=json.loads((d/'manifest_sha256.json').read_text())
for name,h in m.get('files',m).items():
    if name=='file_count': continue
    p=d/name
    if p.exists():
        got=hashlib.sha256(p.read_bytes()).hexdigest()
        print(name, 'OK' if got==h else 'MISMATCH')
PY
```

## Notes
- Toy 16-bit 2-round SPN only. Authorized/synthetic target. Not real cryptography.
- Do not overwrite HEARTFORGE baseline artifacts in `reports/baseline_run/`.
