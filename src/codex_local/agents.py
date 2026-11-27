"""Governed agents that protect, maintain, build and train the LLM (stdlib only).

Design rules:
- Agents observe and PROPOSE. Anything with side effects (training, writes)
  needs approve=True, passed explicitly by a human-controlled caller.
- Protector findings block the Trainer.
- Every report is appended to a hash-chained JSONL journal.
- Status: unit-tested on small fixtures. Not a security product.
"""
import hashlib
import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path

SECRET_PATTERNS = {
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "github_token": re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}"),
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "generic_secret": re.compile(r"(?i)(?:api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"),
}
RISKY_FILES = (".env", ".pem", ".key", ".pt", ".safetensors", ".ckpt")
SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules", ".pytest_cache"}


@dataclass
class Report:
    agent: str
    status: str  # ok | warn | blocked | proposed | error
    summary: str
    findings: list = field(default_factory=list)
    proposals: list = field(default_factory=list)
    ts: float = field(default_factory=time.time)


class Journal:
    def __init__(self, path):
        self.path = Path(path)

    def _last_hash(self):
        if not self.path.exists():
            return "0" * 64
        lines = self.path.read_text().strip().splitlines()
        return json.loads(lines[-1])["hash"] if lines else "0" * 64

    def append(self, report):
        prev = self._last_hash()
        body = json.dumps(asdict(report), sort_keys=True)
        h = hashlib.sha256((prev + body).encode()).hexdigest()
        with open(self.path, "a") as f:
            f.write(json.dumps({"prev": prev, "body": body, "hash": h}) + "\n")

    def verify(self):
        prev = "0" * 64
        if not self.path.exists():
            return True
        for line in self.path.read_text().strip().splitlines():
            e = json.loads(line)
            if e["prev"] != prev or hashlib.sha256((prev + e["body"]).encode()).hexdigest() != e["hash"]:
                return False
            prev = e["hash"]
        return True

    def entries(self, n=20):
        if not self.path.exists():
            return []
        lines = self.path.read_text().strip().splitlines()[-n:]
        return [json.loads(json.loads(l)["body"]) for l in lines]


def _iter_files(root):
    for p in Path(root).rglob("*"):
        if p.is_file() and not (set(p.parts) & SKIP_DIRS):
            yield p


class ProtectorAgent:
    name = "protector"

    def run(self, root, **_):
        findings = []
        for p in _iter_files(root):
            rel = str(p.relative_to(root))
            if p.name.endswith(RISKY_FILES) or p.name == ".env":
                findings.append(f"risky file present: {rel}")
            try:
                text = p.read_text(errors="ignore") if p.stat().st_size < 1_000_000 else ""
            except OSError:
                continue
            for label, pat in SECRET_PATTERNS.items():
                if "agents.py" in rel:
                    continue
                if pat.search(text):
                    findings.append(f"possible {label} in {rel}")
        status = "blocked" if findings else "ok"
        return Report(self.name, status, f"{len(findings)} finding(s)", findings)


class MaintainerAgent:
    name = "maintainer"

    def run(self, root, **_):
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                           cwd=root, capture_output=True, text=True, timeout=300,
                           env={"PYTHONPATH": str(Path(root) / "src"), "PATH": "/usr/bin:/bin:/usr/local/bin"})
        tail = (r.stdout.strip().splitlines() or ["no output"])[-1]
        status = "ok" if r.returncode == 0 else "warn"
        return Report(self.name, status, tail, [] if r.returncode == 0 else [r.stdout[-500:]])


class BuilderAgent:
    name = "builder"

    def run(self, root, **_):
        src = Path(root) / "src"
        tests = "\n".join(p.read_text() for p in (Path(root) / "tests").glob("*.py")) if (Path(root) / "tests").exists() else ""
        proposals = []
        for p in sorted(src.rglob("*.py")):
            if p.name == "__init__.py":
                continue
            if p.stem not in tests:
                proposals.append(f"add tests for module {p.stem}")
            for i, line in enumerate(p.read_text().splitlines(), 1):
                if "TODO" in line:
                    proposals.append(f"resolve TODO at {p.name}:{i}")
        return Report(self.name, "proposed" if proposals else "ok", f"{len(proposals)} proposal(s)", [], proposals)


class TrainerAgent:
    name = "trainer"

    def run(self, root, corpus=None, steps=200, approve=False, protector_report=None, **_):
        if protector_report is not None and protector_report.status != "ok":
            return Report(self.name, "blocked", "blocked by protector findings", protector_report.findings[:5])
        if not corpus or not Path(corpus).exists():
            return Report(self.name, "warn", "no corpus file provided; rights-reviewed corpus required")
        manifest = Path(str(corpus) + ".manifest.json")
        if not manifest.exists():
            return Report(self.name, "blocked", "missing corpus manifest (source, license, rights_reviewed)")
        m = json.loads(manifest.read_text())
        if not (m.get("license") and m.get("source") and m.get("rights_reviewed") is True):
            return Report(self.name, "blocked", "manifest incomplete or rights not reviewed")
        cmd = f"python -m codex_local.train --data {corpus} --steps {steps}"
        if not approve:
            return Report(self.name, "proposed", "training run ready; needs human approval", [], [cmd])
        try:
            import torch  # noqa: F401
        except ImportError:
            return Report(self.name, "error", "torch not installed; cannot train", [], [cmd])
        r = subprocess.run(cmd.split(), cwd=root, capture_output=True, text=True,
                           env={"PYTHONPATH": str(Path(root) / "src"), "PATH": "/usr/bin:/bin:/usr/local/bin"})
        ok = r.returncode == 0
        return Report(self.name, "ok" if ok else "error", (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1])


class Orchestrator:
    def __init__(self, root, journal_path):
        self.root = str(root)
        self.journal = Journal(journal_path)
        self.agents = {a.name: a for a in (ProtectorAgent(), MaintainerAgent(), BuilderAgent(), TrainerAgent())}

    def run_agent(self, name, **kw):
        if name not in self.agents:
            raise KeyError(name)
        rep = self.agents[name].run(self.root, **kw)
        self.journal.append(rep)
        return rep

    def run_cycle(self, corpus=None, steps=200, approve=False):
        reports = []
        prot = self.run_agent("protector")
        reports.append(prot)
        reports.append(self.run_agent("maintainer"))
        reports.append(self.run_agent("builder"))
        reports.append(self.run_agent("trainer", corpus=corpus, steps=steps, approve=approve, protector_report=prot))
        return reports
