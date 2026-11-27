import pytest
from codex_local.tokenizer import ByteBPE
from codex_local import tasks, harness
from codex_local.broker import Broker, CapabilityError


def test_tokenizer_roundtrip_and_compression():
    corpus = ["def add(a, b):\n    return a + b\n"] * 20
    tok = ByteBPE.train(corpus, num_merges=30)
    s = "def add(a, b):\n    return a + b\n \u00e9"
    assert tok.decode(tok.encode(s)) == s
    assert len(tok.encode(corpus[0])) < len(corpus[0].encode())


def test_tokenizer_deterministic():
    c = ["hello hello hello world"] * 5
    assert ByteBPE.train(c, 10).merges == ByteBPE.train(c, 10).merges


def test_tasks_deterministic():
    assert tasks.generate(7) == tasks.generate(7)


def test_buggy_fails_and_fix_passes():
    for seed in range(10):
        t = tasks.generate(seed)
        assert not harness.evaluate(t, t.buggy_code)["solved"]
    t = tasks.generate(1)
    fixes = {"add": "def add(a, b):\n    return a + b\n",
             "double": "def double(a):\n    return a * 2\n",
             "maximum": "def maximum(a, b):\n    return max(a, b)\n"}
    assert harness.evaluate(t, fixes[t.entrypoint])["solved"]


def test_timeout():
    t = tasks.generate(1)
    r = harness.evaluate(t, f"def {t.entrypoint}(*a):\n    while True: pass\n", timeout=1)
    assert r["error"] == "timeout"


def test_broker(tmp_path):
    b = Broker(tmp_path, {"read_file", "write_file"})
    b.write_file("a.txt", "x")
    assert b.read_file("a.txt") == "x"
    with pytest.raises(CapabilityError):
        b.read_file("../etc/passwd")
    with pytest.raises(CapabilityError):
        Broker(tmp_path, {"read_file"}).write_file("a.txt", "y")


def test_model_forward():
    torch = pytest.importorskip("torch")
    from codex_local.model import TinyLM
    m = TinyLM(300, d=32, layers=1, heads=2, ctx=16)
    ids = torch.randint(0, 300, (2, 16))
    logits, loss = m(ids, ids)
    assert logits.shape == (2, 16, 300) and loss.item() > 0
