import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from crypton.success_metrics import classify, aggregate

def test_true_key():
    o = classify(found_key=42, actual_key=42, oracle_match=True)
    assert o.true_key_success and o.oracle_match and not o.false_positive and not o.failure

def test_false_positive_oracle_match():
    o = classify(found_key=99, actual_key=42, oracle_match=True)
    assert not o.true_key_success and o.oracle_match and o.false_positive and not o.failure

def test_failure_none():
    o = classify(found_key=None, actual_key=42, oracle_match=False)
    assert o.failure and not o.true_key_success and not o.oracle_match

def test_incorrect_key_not_counted_as_true_success():
    # deliberate incorrect-key case
    o = classify(found_key=1, actual_key=2, oracle_match=False)
    assert not o.true_key_success
    assert o.failure  # oracle didn't match

def test_aggregate():
    outcomes = [
        classify(1,1,True),
        classify(2,1,True),  # oracle-match wrong key
        classify(None,1,False),
    ]
    a = aggregate(outcomes)
    assert a['n']==3
    assert a['true_key_success_count']==1
    assert a['false_positive_count']==1
    assert a['failure_count']==1
    assert abs(a['true_key_success_rate'] - 1/3) < 1e-9

if __name__ == '__main__':
    test_true_key(); test_false_positive_oracle_match(); test_failure_none()
    test_incorrect_key_not_counted_as_true_success(); test_aggregate()
    print('PASS')
