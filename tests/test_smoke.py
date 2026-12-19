import json, random, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from heartforge.config import ModelConfig, DataConfig, TrainConfig, EvalConfig, ExperimentConfig
from data_engine.corpus import build_char_dataset
from foundation_models.transformer import make_model
from training_engine.train import train_experiment, evaluate_model
from recursive_improvement.program_invention import validate_program, invent_beyond_templates, behavior_signature


def test_dataset_split():
    d = build_char_dataset('tiny_shakespeare_sample', train_fraction=0.7, val_fraction=0.15, seq_len=8, stride=8, seed=0)
    assert d['train_seqs']
    assert d['val_seqs']
    assert d['test_seqs']
    # disjointness by token ranges (approximate via counts)
    assert d['meta']['train_tokens'] > 0
    assert d['meta']['val_tokens'] > 0
    assert d['meta']['test_tokens'] > 0
    assert d['meta']['split'] == 'train/val_select/test_final'


def test_model_forward_and_loss():
    cfg = ModelConfig(vocab_size=16, d_model=8, n_layers=1, n_heads=2, d_ff=16, max_seq_len=8)
    m = make_model(cfg)
    logits = m.forward_logits([0,1,2,3])
    assert len(logits) == 4
    assert len(logits[0]) == 16
    loss, n = m.loss_on_sequence([0,1,2,3,4])
    assert n == 4
    assert loss.data > 0


def test_train_one_step_improves_or_runs():
    exp = ExperimentConfig(
        name='test',
        model=ModelConfig(vocab_size=64, d_model=8, n_layers=1, n_heads=2, d_ff=16, max_seq_len=8, seed=0),
        data=DataConfig(dataset='tiny_shakespeare_sample', train_fraction=0.7, val_fraction=0.15, seq_len=8, stride=8, seed=0),
        train=TrainConfig(steps=2, batch_size=2, lr=0.05, seed=0),
        evaluation=EvalConfig(max_batches=2, seed=0),
    )
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        summ = train_experiment(exp, td, run_name='t')
        assert summ['steps_completed'] == 2
        assert 'test_after' in summ
        assert 'eval_after' in summ
        assert summ['test_after']['loss'] > 0


def test_program_invention_v2():
    seeds = [r'''
def choose_arm(n_arms, budget, pull, rng):
    pulls = [0]*n_arms; wins = [0.0]*n_arms
    for i in range(min(n_arms, max(1,2))):
        if sum(pulls) >= budget: break
        o = pull(i); pulls[i]+=1; wins[i]+=o
    while sum(pulls) < budget:
        total = sum(pulls)
        def sc(i):
            if pulls[i]==0: return 0.5
            return wins[i]/pulls[i] + 1.0 * math.sqrt(math.log(max(1,total))/pulls[i])
        i = max(range(n_arms), key=sc)
        o = pull(i); pulls[i]+=1; wins[i]+=o
    return max(range(n_arms), key=lambda i: (wins[i]/pulls[i] if pulls[i] else -1, pulls[i]))
''']
    seed_objs = []
    for i,c in enumerate(seeds):
        ok,reason = validate_program(c)
        assert ok, reason
        seed_objs.append({'id':f's{i}','code':c,'validated':ok,'validation':reason})
    invented = invent_beyond_templates(seed_objs, random.Random(0), n=4, salt='test')
    assert len(invented) >= 1
    assert all(x['validated'] for x in invented)
    sigs = {x.get('behavior_signature') for x in invented}
    assert len(sigs) == len(invented)


def run_all():
    tests = [test_dataset_split, test_model_forward_and_loss, test_train_one_step_improves_or_runs, test_program_invention_v2]
    failed = []
    for t in tests:
        try:
            t()
            print(f'PASS {t.__name__}')
        except Exception as e:
            print(f'FAIL {t.__name__}: {e}')
            failed.append((t.__name__, str(e)))
    print(f'--- {len(tests)-len(failed)}/{len(tests)} passed ---')
    return 1 if failed else 0

if __name__ == '__main__':
    raise SystemExit(run_all())
