#!/usr/bin/env python3
"""Validate CAIN42_PUBLICATION_STATUS.json against actual remote git state and local file presence.
The file is a dated snapshot. A pinned commit passes if it is the branch head today or an ancestor of it: the record is
still part of the published history. A pin that is no longer in the history fails (history rewritten or wrong pin).
No secrets. Uses git ls-remote and local filesystem checks.
"""
import atexit, json, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
status = json.loads((root/'CAIN42_PUBLICATION_STATUS.json').read_text())
errors=[]; checks=[]

def ls_remote_head(url, branch):
    r=subprocess.run(['git','ls-remote',url,f'refs/heads/{branch}'], capture_output=True, text=True)
    if r.returncode!=0: return None
    line=r.stdout.strip().split()
    return line[0] if line else None

_histories={}
def contains(url, branch, commit):
    """True if commit is on the branch. Downloads commit objects only."""
    key=(url,branch)
    if key not in _histories:
        d=tempfile.mkdtemp(); atexit.register(shutil.rmtree,d,ignore_errors=True)
        r=subprocess.run(['git','clone','-q','--bare','--filter=tree:0','--single-branch','--branch',branch,url,d+'/r'],capture_output=True,text=True)
        _histories[key]=d+'/r' if r.returncode==0 else None
    g=_histories[key]
    return bool(g) and subprocess.run(['git','-C',g,'merge-base','--is-ancestor',commit,'HEAD'],capture_output=True).returncode==0

def pin(name, label, url, branch, expected):
    actual=ls_remote_head(url,branch)
    state='current' if actual and actual==expected else 'ancestor' if actual and expected and contains(url,branch,expected) else 'not in history' if actual else 'branch not readable'
    ok=state in('current','ancestor')
    checks.append({'check':f'{name}:{label}','expected':expected,'actual':actual,'state':state,'ok':ok})
    if not ok: errors.append(f'{name} {label}: pinned {expected} {state}, head is {actual}')

# local evidence paths
for k,p in status.get('evidence_paths',{}).items():
    ok=(root/p).exists()
    checks.append({'check':f'evidence_path:{k}','path':p,'ok':ok})
    if not ok: errors.append(f'missing evidence path {p}')

# remote heads
for name, repo in status.get('repositories',{}).items():
    url=repo['url'] + '.git'
    pin(name,'default_branch_head',url,repo['default_branch'],repo.get('default_branch_head'))
    for bf,hf in [('research_branch','research_branch_head'),('integration_branch','integration_branch_head'),('docs_branch','docs_branch_head'),('evolution_branch','evolution_branch_head')]:
        if bf in repo: pin(name,bf,url,repo[bf],repo.get(hf))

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
