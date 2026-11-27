# Codex Local

Open-source, offline-first LLM and coding-agent research from CodexImmortal.
Trained from scratch, runs locally, no hosted model API.

**Status: research preview (v0.0.1).** No model has been trained. There are no released weights and no benchmark results. Nothing here should be read as a performance claim.

## What exists today

| Component | File | Status |
|---|---|---|
| Byte-level BPE tokenizer (pure Python) | `src/codex_local/tokenizer.py` | Unit-tested |
| Deterministic coding-task generator with hidden tests | `src/codex_local/tasks.py` | Unit-tested |
| Evaluation harness (subprocess + timeout) | `src/codex_local/harness.py` | Unit-tested |
| Capability broker (path and permission checks) | `src/codex_local/broker.py` | Unit-tested |
| Tiny decoder-only transformer, random init | `src/codex_local/model.py` | Forward-pass test only; skipped where torch is not installed |

## Quick start

```bash
pip install -e ".[dev]"
pytest -q
# optional model code
pip install -e ".[model]"
```

## Roadmap

1. Train the tokenizer on a rights-reviewed corpus.
2. Train a small pilot model (roughly 100-300M parameters) and publish measured results.
3. Add multi-turn trajectory fine-tuning and sandboxed tool execution.
4. Publish a model card and weights only after executed evaluation.

## Safety note

The harness runs candidate code in a subprocess with a timeout. That is not a security sandbox. Run untrusted code only inside an isolated VM or container.

## License

Apache-2.0. Add the standard LICENSE text file before relying on this; see the repository's license setting.
