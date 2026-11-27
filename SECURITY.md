# Security Policy

Codex Local is a research preview (v0.0.1). It has not had an independent security audit. Please treat it accordingly.

## Supported versions

| Version | Supported |
|---|---|
| `main` branch | Yes, best effort |
| Tagged releases | None yet |

There are no stable releases. Fixes land on `main`.

## Reporting a vulnerability

Please do not open a public issue, pull request or discussion for a security problem.

Report it privately using GitHub's "Report a vulnerability" button on the repository's Security tab (private security advisories). If that option is not available, open a public issue that says only that you have a security concern and asks for a private contact channel. Do not include details in that issue.

Include as much of the following as you can:

- What the issue is and which file or component it affects.
- Steps to reproduce, or a minimal proof of concept.
- The impact you expect.
- Your environment (OS, Python version, whether `torch` is installed).

## What to expect

This is a small project maintained without a dedicated security team. We aim to acknowledge reports within a few business days and to share a plan or fix as soon as one is ready. These are goals, not guarantees. We will credit reporters who want credit.

## Scope

In scope:

- The code in this repository, including the tokenizer, task generator, evaluation harness, capability broker, agents, training and generation scripts, and the local web UI.
- Bypasses of the capability broker's path and permission checks.
- Authentication bypass of the web UI's session token.
- Tampering that the agent journal's hash chain should detect but does not.

Out of scope:

- Running untrusted code through the evaluation harness. It uses a subprocess with a timeout and is not a security sandbox. Run untrusted code only inside an isolated VM or container.
- Exposing the web UI to a network. It is designed for `127.0.0.1` only and has no real user authentication.
- Weaknesses in third-party dependencies. Please report those upstream.
- The Protector agent missing a secret. It is a basic pattern scanner, not a complete secret-scanning tool.
- Vulnerabilities in models you train yourself, or in output quality.

## Known limitations

- The harness executes candidate code with the privileges of the user running it.
- The web UI session token protects against casual cross-site requests but is not a substitute for a full authentication system.
- The journal's hash chain detects edits to earlier entries. It does not stop someone who can rewrite the whole file from recomputing it.
- Checkpoints saved with `torch.save` are Python pickles. Only load checkpoints you created or trust.

## Safe harbor

If you make a good-faith effort to follow this policy, avoid harming other people's data or systems, and give us reasonable time to respond before disclosing publicly, we will not pursue action against you for your research.
