#!/usr/bin/env python3
import json, sys, hashlib, platform, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from crypton.genesis_iv import run_genesis_iv

def sha256_file(p:Path):
    h=hashlib.sha256(); h.update(p.read_bytes()); return h.hexdigest()

def main():
    out = ROOT / 'reports' / 'crypton_genesis_iv'
    out.mkdir(parents=True, exist_ok=True)
    env={"python":sys.version,"platform":platform.platform(),"time":int(time.time())}
    (out/'env.json').write_text(json.dumps(env,indent=2))
    print('[genesis-iv] running multi-seed compounding experiment...')
    res = run_genesis_iv(seeds=[0,1,2], generations=6, budget=6, n_samples=4096, rounds=4)
    (out/'genesis_iv_results.json').write_text(json.dumps(res,indent=2))
    # small summary
    summary={
        "suite":res["suite"],
        "config":res["config"],
        "predeclared_primary_outcome":res["predeclared_primary_outcome"],
        "secondary_outcomes":res["secondary_outcomes"],
        "aggregate":res["aggregate"],
        "transfer_aggregate":res["transfer_aggregate"],
        "elapsed_s":res["elapsed_s"],
        "notes":res["notes"]
    }
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    # manifest
    manifest={ "files": {str(p.relative_to(ROOT)): sha256_file(p) for p in sorted(out.rglob('*')) if p.is_file()} }
    (out/'manifest_sha256.json').write_text(json.dumps(manifest,indent=2))
    print(json.dumps({"primary":res["predeclared_primary_outcome"],"secondary":res["secondary_outcomes"],"elapsed_s":res["elapsed_s"]}, indent=2))
    return 0

if __name__=='__main__':
    raise SystemExit(main())
