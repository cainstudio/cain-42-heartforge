# Reproduce / verify (independent third party)

## What this is
Preregistered toy SPN policy-selection experiment (NULL/NOT SUPPORTED). Not RSI/AGI proof.

## One-command verification (from clean clone)
```bash
git clone --depth 1 --branch research/rsi-policy-selection-v2 https://github.com/cainstudio/cain-42-heartforge.git
cd cain-42-heartforge
python3 - <<'PY'
import json,hashlib
from pathlib import Path
out=Path('reports/rsi_policy_selection_v2')
m=json.loads((out/'manifest_sha256.json').read_text())
bad=[]
for rel,eh in m.items():
    b=Path(out/rel).read_bytes(); h=hashlib.sha256(b).hexdigest()
    if h!=eh: bad.append(rel)
raw=json.loads((out/'raw_records.json').read_text())['records']
s=json.loads((out/'summary.json').read_text())
from collections import defaultdict
by=defaultdict(list)
for r in raw: by[(r['seed'],r['generation'])].append(r)
per=defaultdict(list)
for (seed,gen),rows in by.items(): per[gen].append(sum(1 for x in rows if x['true_key_recovered'])/len(rows))
recomp={g:sum(v)/len(v) for g,v in per.items()}
mismatch={g for g in recomp if abs(recomp[g]-s['summary_true_key'][g]['mean'])>1e-9}
print({'manifest_bad':bad,'mismatch':sorted(mismatch),'records':len(raw),'recomputed':recomp})
PY
```
Expected: `manifest_bad=[]`, `mismatch=[]`, `records=700`, means G0=0.07 G1_selected=0.11 G2_frozen=0.12 G2_inherited_selected=0.16.

## To rerun the experiment
```bash
python3 evolution_viii/rsi_policy_selection_v2.py --auth reports/rsi_policy_selection_v2/authorization.json --out /tmp/rerun
```
(Compare raw outcomes; environment/timestamps will differ.)

## Report an independent replication
Open an issue/PR with: environment, commit SHA, command output, pass/fail, and any discrepancies. Label as independent external replication only if unaffiliated.
