# Codex Local

**Private, offline-first AI for coding and automation. Trained locally, run locally, governed by design.**

Codex Local is an open-source research project from [CodexImmortal](https://codeximmortal.com). It builds small language models and agent tooling that run on your own hardware, with no hosted model API and no data leaving your environment.

> **Status: research preview (v0.0.1).** No model has been trained yet. There are no released weights and no benchmark results, and nothing in this repository should be read as a performance claim. What exists today is the engineering foundation: the tooling needed to train, evaluate, run and govern a local model.

## Why Codex Local

| Need | How Codex Local approaches it |
|---|---|
| Data privacy | Training and inference run on hardware you control. No hosted model endpoint is required. |
| Predictable cost | No per-token billing or provider quota. You pay for your own compute. |
| Auditability | Agent actions are written to a hash-chained journal, so tampering with earlier entries is detectable. |
| Safe automation | Agents propose; people approve. Side effects such as training runs need explicit approval. |
| Data rights | Training is blocked unless a corpus manifest records its source, license and rights review. |

## What we can build for you

CodexImmortal offers custom engineering work built on this foundation. These are services we can scope with you, not packaged products with published results.

- **Private local assistants:** small models and tooling for coding or domain tasks, deployed inside your environment.
- **Evaluation harnesses:** deterministic task generators with hidden tests, so you can measure whether a model or agent actually works on your tasks.
- **Governed agent workflows:** agents with explicit permissions, approval gates and an auditable journal.
- **Offline and air-gapped deployments:** packaging and documentation for environments without internet access.
- **Security and hygiene automation:** repository scanning, test automation and maintenance agents tailored to your codebase.

To discuss a project, visit [codeximmortal.com](https://codeximmortal.com) or open an issue in this repository.

## What exists today

| Component | File | Verification status |
|---|---|---|
| Byte-level BPE tokenizer (pure Python) | `src/codex_local/tokenizer.py` | Unit-tested |
| Deterministic coding-task generator with hidden tests | `src/codex_local/tasks.py` | Unit-tested |
| Evaluation harness (subprocess with timeout) | `src/codex_local/harness.py` | Unit-tested |
| Capability broker (permission and path checks) | `src/codex_local/broker.py` | Unit-tested |
| Tiny decoder-only transformer, random init | `src/codex_local/model.py` | Forward-pass test only; skipped where torch is not installed |
| Training loop | `src/codex_local/train.py` | Batching helpers unit-tested; the torch loop has not been run by the maintainers' tooling |
| Text generation | `src/codex_local/generate.py` | Sampling unit-tested; the torch path has not been run by the maintainers' tooling |
| Governed agents | `src/codex_local/agents.py` | Unit-tested on small fixtures |
| Local web UI | `src/codex_local/webui.py` | Unit-tested (token check, status, agent runs) |

## Quick start

```bash
pip install -e ".[dev]"
pytest -q
# optional: model code (training and generation need torch)
pip install -e ".[model]"
```

### Train and generate

```bash
python -m codex_local.train --data corpus.txt --steps 200 --out checkpoint.pt
python -m codex_local.generate --ckpt checkpoint.pt --prompt "def add" --max-new 100
```

Use only text you have the rights to train on. A tiny model trained for a few hundred steps will produce poor output. Treat this as a pipeline check, not a capable model.

### Web UI

```bash
python -m codex_local.webui --root . --port 8765
```

The dashboard binds to `127.0.0.1` by default. Each page load embeds a session token that action requests must include. Do not expose this server to a network without adding real authentication.

## Governed agents

Four agents help protect, maintain, build and train the project. They observe and propose, and anything with side effects needs explicit human approval.

| Agent | Role | Limits |
|---|---|---|
| Protector | Scans for common secret patterns and risky files such as `.env`, `.pem`, `.pt` and `.safetensors` | Pattern matching only; not a replacement for a full secret scanner |
| Maintainer | Runs the test suite and reports the result | Reports; does not fix |
| Builder | Proposes work: modules without tests and TODO comments | Proposes only; writes no code |
| Trainer | Prepares a training run | Needs a corpus manifest and explicit approval; blocked by Protector findings |

Training requires `corpus.txt.manifest.json` next to the corpus file, with `source`, `license` and `rights_reviewed: true`. Every agent report is appended to `agent_journal.jsonl`, a hash-chained log.

## Roadmap

1. Train the tokenizer on a rights-reviewed corpus.
2. Train a small pilot model (roughly 100-300M parameters) and publish measured results.
3. Add multi-turn trajectory fine-tuning and sandboxed tool execution.
4. Publish a model card and weights only after executed evaluation.

Roadmap items are plans, not commitments or delivered features.

## Security notes

- The evaluation harness runs candidate code in a subprocess with a timeout. That is not a security sandbox. Run untrusted code only inside an isolated VM or container.
- The Protector agent is a basic scanner. Use a dedicated secret-scanning tool for production repositories.
- To report a vulnerability, please open a private security advisory on this repository.

## Contributing

Issues and pull requests are welcome. Please run `pytest -q` before submitting, and do not include data or code you do not have the rights to share.

## License

Apache-2.0. The standard LICENSE text file still needs to be added to this repository.
