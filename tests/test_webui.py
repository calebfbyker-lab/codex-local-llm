import json
import threading
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer
from codex_local.agents import Orchestrator
from codex_local.webui import make_handler


def start(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()
    o = Orchestrator(tmp_path, tmp_path / "j.jsonl")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(o, "tok"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}"


def test_page_and_status(tmp_path):
    srv, url = start(tmp_path)
    try:
        html = urllib.request.urlopen(url + "/").read().decode()
        assert "Codex Local" in html and "tok" in html
        st = json.loads(urllib.request.urlopen(url + "/api/status").read())
        assert st["journal_ok"] is True
    finally:
        srv.shutdown()


def test_post_requires_token(tmp_path):
    srv, url = start(tmp_path)
    try:
        req = urllib.request.Request(url + "/api/run/protector", data=b"{}", method="POST")
        try:
            urllib.request.urlopen(req)
            assert False
        except urllib.error.HTTPError as e:
            assert e.code == 403
        req = urllib.request.Request(url + "/api/run/protector", data=b"{}", method="POST", headers={"X-Token": "tok"})
        d = json.loads(urllib.request.urlopen(req).read())
        assert d["reports"][0]["agent"] == "protector"
    finally:
        srv.shutdown()


def test_unknown_agent(tmp_path):
    srv, url = start(tmp_path)
    try:
        req = urllib.request.Request(url + "/api/run/nope", data=b"{}", method="POST", headers={"X-Token": "tok"})
        try:
            urllib.request.urlopen(req)
            assert False
        except urllib.error.HTTPError as e:
            assert e.code == 404
    finally:
        srv.shutdown()
