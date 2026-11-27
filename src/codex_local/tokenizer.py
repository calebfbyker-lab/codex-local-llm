"""Byte-level BPE tokenizer trained locally. Pure Python, no network."""
import json
from collections import Counter


class ByteBPE:
    def __init__(self, merges=None):
        self.merges = [tuple(m) for m in (merges or [])]
        self.ranks = {m: i for i, m in enumerate(self.merges)}

    @classmethod
    def train(cls, texts, num_merges=256):
        seqs = [list(t.encode("utf-8")) for t in texts]
        merges = []
        for i in range(num_merges):
            counts = Counter()
            for s in seqs:
                counts.update(zip(s, s[1:]))
            if not counts:
                break
            pair, n = max(counts.items(), key=lambda kv: (kv[1], -kv[0][0], -kv[0][1]))
            if n < 2:
                break
            new_id = 256 + i
            merges.append(pair)
            seqs = [cls._merge(s, pair, new_id) for s in seqs]
        return cls(merges)

    @staticmethod
    def _merge(seq, pair, new_id):
        out, i = [], 0
        while i < len(seq):
            if i < len(seq) - 1 and (seq[i], seq[i + 1]) == pair:
                out.append(new_id)
                i += 2
            else:
                out.append(seq[i])
                i += 1
        return out

    def encode(self, text):
        seq = list(text.encode("utf-8"))
        for i, pair in enumerate(self.merges):
            seq = self._merge(seq, pair, 256 + i)
        return seq

    def decode(self, ids):
        table = {i: bytes([i]) for i in range(256)}
        for i, (a, b) in enumerate(self.merges):
            table[256 + i] = table[a] + table[b]
        return b"".join(table[i] for i in ids).decode("utf-8", errors="replace")

    @property
    def vocab_size(self):
        return 256 + len(self.merges)

    def save(self, path):
        with open(path, "w") as f:
            json.dump({"merges": self.merges}, f)

    @classmethod
    def load(cls, path):
        with open(path) as f:
            return cls(json.load(f)["merges"])
