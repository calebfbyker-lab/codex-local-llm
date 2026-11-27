import random
import pytest
from codex_local.tokenizer import ByteBPE
from codex_local.train import make_stream, split_stream, get_batch


def test_batches_are_shifted_by_one():
    ids = list(range(100))
    xs, ys = get_batch(ids, 4, 8, random.Random(0))
    for x, y in zip(xs, ys):
        assert len(x) == len(y) == 8
        assert [v + 1 for v in x] == y


def test_batch_deterministic_with_seed():
    ids = list(range(200))
    assert get_batch(ids, 3, 8, random.Random(1)) == get_batch(ids, 3, 8, random.Random(1))


def test_short_stream_raises():
    with pytest.raises(ValueError):
        get_batch([1, 2, 3], 1, 8, random.Random(0))


def test_stream_and_split():
    tok = ByteBPE.train(["abab abab abab"] * 5, num_merges=5)
    ids = make_stream(["abab", "abab"], tok)
    a, b = split_stream(ids, 0.5)
    assert a + b == ids and len(a) >= 1
