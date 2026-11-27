"""Local web UI (stdlib only). Binds to 127.0.0.1 by default.

Run:  python -m codex_local.webui --root . --port 8765
POST actions require the per-session token embedded in the page.
Training from the UI requires ticking the approval box.
"""
import argparse
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .agents import Orchestrator

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Codex Local</title>
<style>body{font-family:system-ui;margin:2rem auto;max-width:860px;padding:0 1rem}
button{margin:.2rem;padding:.5rem 1rem}pre{background:#111;color:#ddd;padding:1rem;overflow:auto}
.ok{color:#2a2}.warn{color:#c80}.blocked,.error{color:#c22}.proposed{color:#26c}</style></head><body>
<h1>Codex Local</h1><p>Research preview. No model has been trained unless you trained one.</p>
<div id="btns"></div>
<label>Corpus path <input id="corpus" size="40"></label>
<label><input type="checkbox" id="approve"> I approve training runs</label>
<h3>Latest reports</h3><div id="out"></div>
<script>
const TOKEN="__TOKEN__";
const names=["protector","maintainer","builder","trainer"];
const btns=document.getElementById("btns");
names.concat(["cycle"]).forEach(n=>{const b=document.createElement("button");b.textContent="Run "+n;
b.onclick=()=>run(n);btns.appendChild(b);});
async function run(n){const r=await fetch("/api/run/"+n,{method:"POST",headers:{"X-Token":TOKEN,"Content-Type":"application/json"},
body:JSON.stringify({corpus:document.getElementById("corpus").value||null,approve:document.getElementById("approve").checked})});
render(await r.json());}
function esc(s){return String(s).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));}
function render(d){const reps=d.reports||[];document.getElementById("out").innerHTML=reps.map(r=>
"<h4>"+esc(r.agent)+" <span class=\""+esc(r.status)+"\">"+esc(r.status)+"</span></h4><p>"+esc(r.summary)+"</p>"+
(r.findings.length?"<pre>"+esc(r.findings.join("\n"))+"</pre>":"")+(r.proposals.length?"<pre>"+esc(r.proposals.join("\n"))+"</pre>":"")).join("")
+"<p>Journal integrity: "+(d.journal_ok?"verified":"BROKEN")+"</p>";}
fetch("/api/status").then(r=>r.json()).then(render);
</script></body></html>"""


def make_handler(orch, token):
    class H(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype="application/json"):
            data = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/":
                self._send(200, PAGE.replace("__TOKEN__", token), "text/html; charset=utf-8")
            elif self.path == "/api/status":
                self._send(200, json.dumps({"reports": orch.journal.entries(4), "journal_ok": orch.journal.verify()}))
            else:
                self._send(404, "{}")

        def do_POST(self):
            if self.headers.get("X-Token") != token:
                return self._send(403, json.dumps({"error": "bad token"}))
            if not self.path.startswith("/api/run/"):
                return self._send(404, "{}")
            name = self.path.rsplit("/", 1)[1]
            n = int(self.headers.get("Content-Length", 0))
            try:
                opts = json.loads(self.rfile.read(n) or b"{}")
            except ValueError:
                return self._send(400, json.dumps({"error": "bad json"}))
            kw = {"corpus": opts.get("corpus"), "approve": opts.get("approve") is True}
            try:
                if name == "cycle":
                    from dataclasses import asdict
                    reps = [asdict(r) for r in orch.run_cycle(**kw)]
                else:
                    from dataclasses import asdict
                    reps = [asdict(orch.run_agent(name, **kw))]
            except KeyError:
                return self._send(404, json.dumps({"error": "unknown agent"}))
            self._send(200, json.dumps({"reports": reps, "journal_ok": orch.journal.verify()}))

        def log_message(self, *a):
            pass
    return H


def serve(root=".", host="127.0.0.1", port=8765):
    orch = Orchestrator(root, Path(root) / "agent_journal.jsonl")
    token = secrets.token_urlsafe(24)
    srv = ThreadingHTTPServer((host, port), make_handler(orch, token))
    print(f"Codex Local UI on http://{host}:{port}")
    srv.serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    serve(a.root, a.host, a.port)
