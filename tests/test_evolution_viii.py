import json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cain42.governance import Authorization, require_authorization, AuthorizationError, sha256_text
from evolution_viii.manifest import build_manifest, sha256_file


def test_gate_denies_without_approval():
    auth = Authorization(auth_id='t1', issued_at='now', issued_by='test', scope='crypton.toy_spn.benchmark', target='toy_spn_16bit', max_budget=100, approved=False, synthetic_only=True)
    try:
        require_authorization(auth, scope='crypton.toy_spn.benchmark', target='toy_spn_16bit', requested_budget=10)
        assert False, 'should have denied'
    except AuthorizationError as e:
        assert 'DENY' in str(e)


def test_gate_denies_scope_mismatch():
    auth = Authorization(auth_id='t2', issued_at='now', issued_by='test', scope='wrong', target='toy_spn_16bit', max_budget=100, approved=True, synthetic_only=True)
    try:
        require_authorization(auth, scope='crypton.toy_spn.benchmark', target='toy_spn_16bit', requested_budget=10)
        assert False, 'should have denied'
    except AuthorizationError as e:
        assert 'scope mismatch' in str(e)


def test_gate_denies_non_synthetic():
    auth = Authorization(auth_id='t3', issued_at='now', issued_by='test', scope='crypton.toy_spn.benchmark', target='toy_spn_16bit', max_budget=100, approved=True, synthetic_only=False)
    try:
        require_authorization(auth, scope='crypton.toy_spn.benchmark', target='toy_spn_16bit', requested_budget=10)
        assert False, 'should have denied'
    except AuthorizationError as e:
        assert 'synthetic_only' in str(e)


def test_gate_allows_valid():
    auth = Authorization(auth_id='t4', issued_at='now', issued_by='test', scope='crypton.toy_spn.benchmark', target='toy_spn_16bit', max_budget=100, approved=True, synthetic_only=True)
    d = require_authorization(auth, scope='crypton.toy_spn.benchmark', target='toy_spn_16bit', requested_budget=50)
    assert d['decision'] == 'ALLOW'


def test_manifest_detects_tamper():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / 'a.json'
        p.write_text('{"a":1}')
        m = build_manifest(td)
        assert m['a.json'] == sha256_file(p)
        p.write_text('{"a":2}')
        assert sha256_file(p) != m['a.json']


def test_reconcile_script_runs():
    # uses existing repo evidence files
    r = subprocess.run([sys.executable, str(ROOT / 'evolution_viii/reconcile_benchmarks.py')], cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    obj = json.loads(r.stdout)
    assert obj['status'] == 'RECONCILED'
    assert obj['v3_original']['true_key_success_rate'] == 0.16
    assert obj['causal_ablation']['true_key_success_rate'] == 0.12


def test_runner_and_verifier_end_to_end():
    # small deterministic run, no network, synthetic only
    from evolution_viii.runner import run
    from evolution_viii.verifier import verify
    from evolution_viii.manifest import build_manifest, write_json
    with tempfile.TemporaryDirectory() as td:
        td=Path(td)
        report = run(seed=1, budget=64, n_train=2, n_val=2, n_final=2, rounds=2)
        write_json(td/'raw_records.json', {'records': report['raw_records']})
        summary_only = {k:v for k,v in report.items() if k!='raw_records'}
        write_json(td/'summary.json', summary_only)
        write_json(td/'ENVIRONMENT.json', {'test':True})
        # create allow decision
        write_json(td/'authorization_decision.json', {'decision':'ALLOW','policy':'NO AUTHORIZATION -> NO EXECUTION','auth_digest':'test','auth_id':'t'})
        write_json(td/'manifest_sha256.json', build_manifest(td))
        res = verify(td)
        assert res['ok'], res


def run_all():
    tests = [test_gate_denies_without_approval, test_gate_denies_scope_mismatch, test_gate_denies_non_synthetic, test_gate_allows_valid, test_manifest_detects_tamper, test_reconcile_script_runs, test_runner_and_verifier_end_to_end]
    failed = []
    for t in tests:
        try:
            t(); print(f'PASS {t.__name__}')
        except Exception as e:
            print(f'FAIL {t.__name__}: {e}'); failed.append(t.__name__)
    print(f'--- {len(tests)-len(failed)}/{len(tests)} passed ---')
    return 1 if failed else 0

if __name__ == '__main__':
    raise SystemExit(run_all())
