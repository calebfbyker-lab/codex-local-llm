import random
from codex_local.generate import sample_token


def test_greedy_picks_argmax():
    assert sample_token([0.1, 2.0, 0.5], temperature=0) == 1


def test_top_k_restricts_choices():
    rng = random.Random(0)
    picks = {sample_token([5.0, 4.0, 0.0, 0.0], 1.0, top_k=2, rng=rng) for _ in range(200)}
    assert picks <= {0, 1}


def test_deterministic_with_seed():
    a = [sample_token([1.0, 1.0, 1.0], 1.0, rng=random.Random(3)) for _ in range(5)]
    b = [sample_token([1.0, 1.0, 1.0], 1.0, rng=random.Random(3)) for _ in range(5)]
    assert a == b


def test_low_temperature_concentrates():
    rng = random.Random(0)
    picks = [sample_token([3.0, 0.0, 0.0], 0.1, rng=rng) for _ in range(100)]
    assert picks.count(0) == 100
