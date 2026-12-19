import json, os, random, sys, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from heartforge.config import ModelConfig, DataConfig, TrainConfig, EvalConfig, ExperimentConfig, canonical_sha256
from foundation_models.micrograd import Value, cross_entropy, clip_grad
from foundation_models.transformer import TinyTransformerLM
from data_engine.corpus import build_char_dataset, CharTokenizer
from training_engine.train import train_experiment
from recursive_improvement.program_invention import validate_program, ast_mutate_program, invent_beyond_templates


def test_config_hash_stable():
    a = ModelConfig()
    b = ModelConfig()
    assert a.to_dict() == b.to_dict()
    assert a.config_hash == b.config_hash
    c = ModelConfig(d_model=64, n_heads=4)
    assert c.config_hash != a.config_hash


def test_config_validation():
    bad = ModelConfig(d_model=15, n_heads=4)
    try:
        bad.validate()
        assert False, "should have raised"
    except ValueError:
        pass


def test_micrograd_backward():
    a = Value(2.0)
    b = Value(-3.0)
    c = a * b + a
    c.backward()
    # dc/da = b + 1 = -2, dc/db = a = 2
    assert abs(a.grad - (-2.0)) < 1e-6
    assert abs(b.grad - 2.0) < 1e-6


def test_cross_entropy_basic():
    # logits strongly favor class 1
    logits = [Value(-5.0), Value(5.0), Value(-5.0)]
    loss = cross_entropy(logits, 1)
    assert loss.data < 0.01
    loss2 = cross_entropy(logits, 0)
    assert loss2.data > 5.0


def test_transformer_forward_and_loss():
    cfg = ModelConfig(vocab_size=16, d_model=8, n_layers=1, n_heads=2, d_ff=16, max_seq_len=8, seed=0)
    m = TinyTransformerLM(cfg)
    seq = [0,1,2,3,4,5,6,7,8]
    loss, n = m.loss_on_sequence(seq)
    assert n == 8
    assert math.isfinite(loss.data)
    assert loss.data > 0
    # backward works
    m.zero_grad()
    loss.backward()
    gn = m.grad_norm()
    assert gn > 0
    # params exist
    assert m.param_count() > 0


def test_tokenizer_roundtrip():
    tok = CharTokenizer.from_text("hello world")
    ids = tok.encode("hello")
    assert tok.decode(ids) == "hello"
    assert tok.vocab_size == len(set("hello world"))


def test_dataset_builds():
    d = build_char_dataset("tiny_shakespeare_sample", train_fraction=0.8, seq_len=8, stride=4, seed=0)
    assert d["meta"]["vocab_size"] > 5
    assert len(d["train_seqs"]) > 0
    assert len(d["val_seqs"]) > 0
    assert len(d["train_seqs"][0]) == 9  # seq_len+1


def test_training_smoke_improves_or_runs(tmp_path: Path):
    cfg = ExperimentConfig(
        name="test",
        model=ModelConfig(vocab_size=64, d_model=8, n_layers=1, n_heads=2, d_ff=16, max_seq_len=8, seed=0),
        data=DataConfig(dataset="tiny_shakespeare_sample", seq_len=8, stride=8, seed=0),
        train=TrainConfig(steps=3, batch_size=1, lr=0.05, log_every=1, seed=0),
        evaluation=EvalConfig(max_batches=2, seed=0),
    )
    res = train_experiment(cfg, tmp_path / "run", run_name="test")
    assert res["steps_completed"] == 3
    assert "eval_before" in res and "eval_after" in res
    assert math.isfinite(res["eval_after"]["loss"])
    assert res["model_param_count"] > 0
    assert (tmp_path / "run" / "summary.json").exists()
    assert (tmp_path / "run" / "checkpoint.json").exists()


def test_program_invention_validates_and_mutates():
    code = r'''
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
'''
    ok, reason = validate_program(code)
    assert ok, reason
    rng = random.Random(0)
    mutants = []
    for k in range(10):
        m = ast_mutate_program(code, rng, salt=str(k))
        if m and m["validated"]:
            mutants.append(m)
    assert len(mutants) >= 1
    # invention beyond templates
    seeds = [{"id":"s0","code":code,"validated":True}]
    invented = invent_beyond_templates(seeds, rng, n=3, salt="test")
    assert len(invented) >= 1
    assert all(x["validated"] for x in invented)


if __name__ == "__main__":
    # minimal runner (no pytest needed)
    import tempfile, traceback
    tests = [
        test_config_hash_stable,
        test_config_validation,
        test_micrograd_backward,
        test_cross_entropy_basic,
        test_transformer_forward_and_loss,
        test_tokenizer_roundtrip,
        test_dataset_builds,
        test_program_invention_validates_and_mutates,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
            passed += 1
        except Exception:
            print(f"FAIL {t.__name__}")
            traceback.print_exc()
            failed += 1
    # tmp_path test
    try:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            test_training_smoke_improves_or_runs(Path(td))
        print("PASS test_training_smoke_improves_or_runs")
        passed += 1
    except Exception:
        print("FAIL test_training_smoke_improves_or_runs")
        traceback.print_exc()
        failed += 1
    print(f"== {passed} passed, {failed} failed ==")
    sys.exit(1 if failed else 0)
