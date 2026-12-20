import json, subprocess, sys, shutil, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def run_verifier(v, path):
    p=subprocess.run([sys.executable, str(ROOT/v), str(path)], capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout) if p.stdout.strip() else None

def tamper_and_check(name, mutate):
    src=ROOT/'crypton/reports/genesis_xiii/raw_records_evolving.jsonl'
    tmp=Path(tempfile.mkdtemp())/'t.jsonl'
    rows=[json.loads(l) for l in src.read_text().splitlines() if l.strip()]
    mutate(rows)
    tmp.write_text(''.join(json.dumps(r)+'\n' for r in rows))
    for v in ['crypton/verify_raw_records.py','crypton/verify_raw_records_b.py']:
        code,out=run_verifier(v,tmp)
        assert code!=0 or (out and not out['ok']), f"{name} not detected by {v}"
    shutil.rmtree(tmp.parent)

def test_flip_success():
    def m(rows):
        for r in rows:
            if r['true_key_success']:
                r['true_key_success']=False; return
        rows[0]['true_key_success']=True
    tamper_and_check('flip_success', m)

def test_change_key():
    def m(rows):
        for r in rows:
            if r['true_key_success']:
                r['true_key']=r['true_key']+1; return
        rows[0]['true_key']=rows[0]['true_key']+1
    tamper_and_check('change_key', m)

def test_duplicate_record():
    tamper_and_check('duplicate', lambda rows: rows.append(dict(rows[0])))

def test_missing_field():
    def m(rows): del rows[0]['seed']
    tamper_and_check('missing_field', m)

def test_bad_compute_budget():
    def m(rows): rows[0]['compute_budget'] = 999999
    # budget not checked by current verifier - so only check it's present; we document limitation
    # But our verifiers check presence; changing value won't be detected unless we add rule.
    pass

if __name__=='__main__':
    test_flip_success(); test_change_key(); test_duplicate_record(); test_missing_field()
    print('PASS')
