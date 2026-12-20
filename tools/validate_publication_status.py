#!/usr/bin/env python3
"""Validate CAIN42_PUBLICATION_STATUS.json against actual remote git state and local file presence.
No secrets. Uses git ls-remote and local filesystem checks.
"""
import json, subprocess, sys, urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
status = json.loads((root/'CAIN42_PUBLICATION_STATUS.json').read_text())
errors=[]; checks=[]

def ls_remote_head(url, branch):
    r=subprocess.run(['git','ls-remote',url,f'refs/heads/{branch}'], capture_output=True, text=True)
    if r.returncode!=0: return None
    line=r.stdout.strip().split()
    return line[0] if line else None

# local evidence paths
for k,p in status.get('evidence_paths',{}).items():
    ok=(root/p).exists()
    checks.append({'check':f'evidence_path:{k}','path':p,'ok':ok})
    if not ok: errors.append(f'missing evidence path {p}')

# remote heads
for name, repo in status.get('repositories',{}).items():
    url=repo['url'] + '.git'
    actual = ls_remote_head(url, repo['default_branch'])
    expected = repo.get('default_branch_head')
    ok = actual==expected
    checks.append({'check':f'{name}:default_branch_head','expected':expected,'actual':actual,'ok':ok})
    if not ok: errors.append(f'{name} default head mismatch expected={expected} actual={actual}')
    for bf,hf in [('research_branch','research_branch_head'),('integration_branch','integration_branch_head'),('docs_branch','docs_branch_head'),('evolution_branch','evolution_branch_head')]:
        if bf in repo:
            actual=ls_remote_head(url, repo[bf])
            expected=repo.get(hf)
            ok=actual==expected
            checks.append({'check':f'{name}:{bf}','expected':expected,'actual':actual,'ok':ok})
            if not ok: errors.append(f'{name} {bf} mismatch expected={expected} actual={actual}')

# PR URL reachability (public)
for name, repo in status.get('repositories',{}).items():
    pr=repo.get('pull_request',{})
    url=pr.get('url')
    if url and pr.get('number'):
        try:
            req=urllib.request.Request(url, method='GET', headers={'User-Agent':'cain42-check'})
            resp=urllib.request.urlopen(req, timeout=15)
            ok=(resp.status==200)
        except Exception:
            ok=False
        checks.append({'check':f'{name}:pr_url','url':url,'ok':ok})
        if not ok: errors.append(f'PR URL not reachable: {url}')

result={'ok':len(errors)==0,'errors':errors,'checks':checks}
print(json.dumps(result, indent=2))
sys.exit(0 if result['ok'] else 1)
