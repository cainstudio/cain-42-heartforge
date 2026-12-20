import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_v3_prereg_exists():
    for name in ['PREREGISTRATION.md','EXPERIMENT_PROTOCOL.md','RESEARCH_HYPOTHESES.md']:
        assert (ROOT/'crypton/reports/benchmark_v3'/name).exists()

def test_strategy_registry_valid():
    r=json.loads((ROOT/'crypton/research/strategy_registry/registry.json').read_text())
    assert r['version']==1
    ids=[s['strategy_id'] for s in r['strategies']]
    assert len(ids)==len(set(ids))
    allowed={'VERIFIED','EXPERIMENTAL','INDEPENDENTLY_REPRODUCED','UNCONFIRMED','REJECTED','SUPERSEDED','EXPERIMENTAL_NEGATIVE_CONTROL','REJECTED_FOR_V2_PROMOTION','REJECTED_FOR_V3_PROMOTION','INCONCLUSIVE','PROPOSED','IMPLEMENTED','PROMOTED'}
    for s in r['strategies']:
        assert s['status'] in allowed
        assert 'rationale' in s and s['rationale']

if __name__=='__main__':
    test_v3_prereg_exists()
    test_strategy_registry_valid()
    print('PASS')
