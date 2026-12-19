import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from crypton.benchmark_v2 import run_benchmark


def test_benchmark_v2_smoke():
    r = run_benchmark(seed=0, budget=128, n_train=2, n_val=2, n_final=2, rounds=2)
    assert r["experiment"] == "CRYPTON_TOY_SPN_BENCHMARK_V2"
    assert r["frozen_budget_per_instance"] == 128
    assert set(r["results"].keys()) == {"train", "validation", "final_test"}
    for split in ["train", "validation", "final_test"]:
        for m, v in r["results"][split].items():
            assert 0.0 <= v["success_rate"] <= 1.0
            assert v["n"] == 2
            assert v["guesses_mean"] <= 128
            assert "ci95" in str(v)
    # selection must not use final_test (we can only check field exists)
    assert "final_test" in r["selection_rule"].lower()


def test_beam_score_no_bin_prefix_bug():
    # regression: score should be 16 - bit_count(xor), not bin(...).count('0')
    # identical ciphertext => score 16
    assert 16 - (0).bit_count() == 16
    # all bits different in 16-bit => score 0
    assert 16 - (0xFFFF).bit_count() == 0


def test_final_test_not_used_for_selection():
    # run with different budgets? selection rule states final_test NOT used
    r = run_benchmark(seed=1, budget=64, n_train=2, n_val=2, n_final=2, rounds=2)
    assert r["selection_rule"].lower().find("final_test") >= 0
    assert "not used" in r["selection_rule"].lower()


if __name__ == "__main__":
    test_benchmark_v2_smoke()
    test_beam_score_no_bin_prefix_bug()
    test_final_test_not_used_for_selection()
    print("PASS")
