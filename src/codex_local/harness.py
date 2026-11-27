"""Evaluation harness: run a candidate solution against hidden tests.

NOTE: executes candidate code in a subprocess with a timeout. This is NOT a
security sandbox. Run untrusted code only inside an isolated VM/container.
"""
import json
import subprocess
import sys

_RUNNER = """
import json, sys
src, entry, tests = json.loads(sys.stdin.read())
ns = {}
exec(src, ns)
f = ns[entry]
ok = sum(1 for a, e in tests if f(*a) == e)
print(json.dumps({"passed": ok, "total": len(tests)}))
"""


def evaluate(task, candidate_code, timeout=5):
    payload = json.dumps([candidate_code, task.entrypoint, [[list(a), e] for a, e in task.hidden_tests]])
    try:
        p = subprocess.run([sys.executable, "-I", "-c", _RUNNER], input=payload,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"passed": 0, "total": len(task.hidden_tests), "error": "timeout"}
    if p.returncode != 0:
        return {"passed": 0, "total": len(task.hidden_tests), "error": p.stderr.strip()[-200:]}
    res = json.loads(p.stdout.strip().splitlines()[-1])
    res["solved"] = res["passed"] == res["total"]
    return res
