# Contributing to Codex Local

Thanks for your interest. Codex Local is a research preview, so the most useful contributions are small, tested and honest about what they verify.

## Set up

```bash
git clone https://github.com/calebfbyker-lab/codex-local-llm
cd codex-local-llm
pip install -e ".[model,dev]"
pytest -q
```

The core package (tokenizer, task generator, harness, broker, agents, web UI) uses only the Python standard library. Only the model, training and generation code needs `torch`. Tests that need torch skip themselves when it is not installed, so please run with `.[model]` installed before changing that code.

## Project layout

| Path | Contents |
|---|---|
| `src/codex_local/` | Package source |
| `tests/` | pytest tests |
| `.github/workflows/ci.yml` | CI that runs `pytest -q` |

## How to contribute

1. Open an issue first for anything larger than a small fix, so we can agree on the approach.
2. Fork the repo and create a branch from `main`.
3. Make a focused change. One logical change per pull request.
4. Add or update tests. New behavior needs a test, and bug fixes need a test that fails without the fix.
5. Run `pytest -q` and confirm it passes.
6. Open a pull request and describe what changed, why, and how you verified it.

## Ground rules

- **Report results honestly.** Do not claim a test passed, a model trained or a benchmark improved unless you ran it. State what you did not run.
- **No unlicensed data.** Do not add training data, model weights, checkpoints or code you do not have the right to share. Training corpora need a manifest recording source, license and rights review.
- **No secrets.** Never commit tokens, keys, `.env` files or credentials. Weights and checkpoints (`.pt`, `.safetensors`) stay out of the repository.
- **Keep agents governed.** Agents may observe and propose. Changes that let an agent take side effects, such as training, writing files or running code, must keep an explicit human approval step and journal logging.
- **Keep the core offline.** Do not add a required dependency on a hosted model API, telemetry or any network service.
- **Be careful with code execution.** The evaluation harness is not a security sandbox. Do not describe it as one.

## Good first contributions

- More task templates for the deterministic task generator, with hidden tests.
- Additional secret patterns for the Protector agent, with tests that avoid real credentials.
- Better tests for the torch code paths, run and reported on your own hardware.
- Documentation fixes and clearer error messages.

## Reporting security issues

Please do not open a public issue for a vulnerability. Use a private security advisory on this repository instead.

## License

By contributing, you agree that your contribution is licensed under the project's Apache-2.0 license.
