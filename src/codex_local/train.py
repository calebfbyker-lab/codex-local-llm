"""Minimal training loop for TinyLM (research code).

Status: the data/batching helpers are unit-tested. The torch training loop
has NOT been executed by the author's tooling; run it yourself and report
real results. No model has been trained and no benchmarks exist.

Usage:
    python -m codex_local.train --data corpus.txt --steps 200
Use only text you have the rights to train on.
"""
import argparse
import random


def make_stream(texts, tokenizer, eos_id=None):
    ids = []
    for t in texts:
        ids.extend(tokenizer.encode(t))
        if eos_id is not None:
            ids.append(eos_id)
    return ids


def split_stream(ids, val_frac=0.1):
    cut = int(len(ids) * (1 - val_frac))
    return ids[:cut], ids[cut:]


def get_batch(ids, batch_size, ctx, rng):
    if len(ids) < ctx + 1:
        raise ValueError("stream shorter than ctx + 1")
    xs, ys = [], []
    for _ in range(batch_size):
        i = rng.randrange(0, len(ids) - ctx)
        xs.append(ids[i:i + ctx])
        ys.append(ids[i + 1:i + ctx + 1])
    return xs, ys


def train(data_path, steps=200, batch_size=8, ctx=64, lr=3e-4, merges=256, seed=0, out="checkpoint.pt"):
    import torch
    from .tokenizer import ByteBPE
    from .model import TinyLM

    rng = random.Random(seed)
    torch.manual_seed(seed)
    with open(data_path, encoding="utf-8") as f:
        text = f.read()
    tok = ByteBPE.train([text], num_merges=merges)
    train_ids, val_ids = split_stream(make_stream([text], tok))
    model = TinyLM(tok.vocab_size, d=64, layers=2, heads=4, ctx=ctx)
    opt = torch.optim.AdamW(model.parameters(), lr=lr)
    history = []
    for step in range(steps):
        xs, ys = get_batch(train_ids, batch_size, ctx, rng)
        _, loss = model(torch.tensor(xs), torch.tensor(ys))
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if step % 20 == 0 or step == steps - 1:
            with torch.no_grad():
                vx, vy = get_batch(val_ids, batch_size, ctx, rng)
                _, vloss = model(torch.tensor(vx), torch.tensor(vy))
            history.append((step, loss.item(), vloss.item()))
            print(f"step {step} train {loss.item():.4f} val {vloss.item():.4f}")
    torch.save({"model": model.state_dict(), "merges": tok.merges, "history": history}, out)
    return history


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--steps", type=int, default=200)
    ap.add_argument("--out", default="checkpoint.pt")
    a = ap.parse_args()
    train(a.data, steps=a.steps, out=a.out)
