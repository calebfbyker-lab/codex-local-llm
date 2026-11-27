import json
from codex_local.agents import (Orchestrator, Journal, Report, ProtectorAgent,
                                BuilderAgent, TrainerAgent)


def make_repo(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "src" / "alpha.py").write_text("x = 1  # TODO later\n")
    (tmp_path / "src" / "beta.py").write_text("y = 2\n")
    (tmp_path / "tests" / "test_alpha.py").write_text("def test_alpha():\n    import alpha\n    assert alpha.x == 1\n")
    return tmp_path


def test_protector_flags_secret_and_risky_file(tmp_path):
    fake = "AKIA" + "A" * 16
    (tmp_path / "a.py").write_text(f"k = '{fake}'\n")
    (tmp_path / "model.pt").write_text("x")
    rep = ProtectorAgent().run(tmp_path)
    assert rep.status == "blocked"
    assert any("aws_access_key" in f for f in rep.findings)
    assert any("model.pt" in f for f in rep.findings)


def test_protector_clean(tmp_path):
    (tmp_path / "a.py").write_text("print('hi')\n")
    assert ProtectorAgent().run(tmp_path).status == "ok"


def test_builder_proposes_missing_tests_and_todos(tmp_path):
    rep = BuilderAgent().run(make_repo(tmp_path))
    assert any("beta" in p for p in rep.proposals)
    assert any("TODO" in p for p in rep.proposals)
    assert not any("tests for module alpha" in p for p in rep.proposals)


def test_trainer_blocked_without_manifest(tmp_path):
    c = tmp_path / "c.txt"
    c.write_text("hello")
    assert TrainerAgent().run(tmp_path, corpus=str(c)).status == "blocked"


def test_trainer_blocked_when_rights_unreviewed(tmp_path):
    c = tmp_path / "c.txt"
    c.write_text("hello")
    (tmp_path / "c.txt.manifest.json").write_text(json.dumps({"source": "me", "license": "MIT", "rights_reviewed": False}))
    assert TrainerAgent().run(tmp_path, corpus=str(c)).status == "blocked"


def test_trainer_proposes_without_approval(tmp_path):
    c = tmp_path / "c.txt"
    c.write_text("hello")
    (tmp_path / "c.txt.manifest.json").write_text(json.dumps({"source": "me", "license": "MIT", "rights_reviewed": True}))
    rep = TrainerAgent().run(tmp_path, corpus=str(c))
    assert rep.status == "proposed" and rep.proposals


def test_trainer_blocked_by_protector(tmp_path):
    bad = Report("protector", "blocked", "x", ["leak"])
    assert TrainerAgent().run(tmp_path, protector_report=bad).status == "blocked"


def test_journal_chain_detects_tampering(tmp_path):
    j = Journal(tmp_path / "j.jsonl")
    j.append(Report("a", "ok", "one"))
    j.append(Report("b", "ok", "two"))
    assert j.verify()
    lines = (tmp_path / "j.jsonl").read_text().splitlines()
    e = json.loads(lines[0])
    e["body"] = e["body"].replace("one", "ONE")
    lines[0] = json.dumps(e)
    (tmp_path / "j.jsonl").write_text("\n".join(lines) + "\n")
    assert not j.verify()


def test_orchestrator_cycle_writes_verified_journal(tmp_path):
    repo = make_repo(tmp_path)
    o = Orchestrator(repo, tmp_path / "journal.jsonl")
    reps = o.run_cycle()
    assert [r.agent for r in reps] == ["protector", "maintainer", "builder", "trainer"]
    assert o.journal.verify()
