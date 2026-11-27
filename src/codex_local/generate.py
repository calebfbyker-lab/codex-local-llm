"""Text generation from a checkpoint saved by codex_local.train (research code).

Status: sample_token() is unit-tested. The torch generation path has NOT been
executed by the author's tooling. No trained model or output quality is claimed.

Usage:
    python -m codex_local.generate --ckpt checkpoint.pt --prompt "def add" --max-new 100
"""
import argparse
import math
import random


def sample_token(logits, temperature=1.0, top_k=0, rng=None):
    """Sample an index from a list of logits. temperature <= 0 means greedy."""
    rng = rng or random.Random()
    if temperature <= 0:
        return max(range(len(logits)), key=lambda i: logits[i])
    idx = list(range(len(logits)))
    if top_k and 0 < top_k < len(logits):
        idx = sorted(idx, key=lambda i: logits[i], reverse=True)[:top_k]
    scaled = [logits[i] / temperature for i in idx]
    m = max(scaled)
    weights = [math.exp(s - m) for s in scaled]
    return rng.choices(idx, weights=weights, k=1)[0]


def generate(ckpt_path, prompt, max_new=100, temperature=0.8, top_k=40, heads=4, seed=0):
    import torch
    from .tokenizer import ByteBPE
    from .model import TinyLM

    ck = torch.load(ckpt_path, map_location="cpu")
    sd = ck["model"]
    vocab, d = sd["tok.weight"].shape
    ctx = sd["pos.weight"].shape[0]
    layers = len({k.split(".")[1] for k in sd if k.startswith("blocks.")})
    model = TinyLM(vocab, d=d, layers=layers, heads=heads, ctx=ctx)
    model.load_state_dict(sd)
    model.eval()
    tok = ByteBPE(ck["merges"])
    rng = random.Random(seed)
    ids = tok.encode(prompt)
    if not ids:
        raise ValueError("prompt is empty after tokenization")
    with torch.no_grad():
        for _ in range(max_new):
            window = ids[-ctx:]
            logits, _ = model(torch.tensor([window]))
            ids.append(sample_token(logits[0, -1].tolist(), temperature, top_k, rng))
    return tok.decode(ids)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--max-new", type=int, default=100)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--top-k", type=int, default=40)
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    print(generate(a.ckpt, a.prompt, a.max_new, a.temperature, a.top_k, a.heads, a.seed))
