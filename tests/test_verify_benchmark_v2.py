import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from crypton.verify_benchmark_v2 import verify

def test_verify_benchmark_v2_artifacts():
    base = ROOT / 'crypton/reports/benchmark_v2'
    out = verify(str(base/'result.json'), str(base/'manifest_sha256.json'))
    assert out['hash_ok'] is True
    assert out['recalc_matches_reported'] is True
    assert out['mismatches'] == []

if __name__=='__main__':
    test_verify_benchmark_v2_artifacts()
    print('PASS')
