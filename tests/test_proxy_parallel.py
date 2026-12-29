"""C3 for parallel Terminal-Bench workers (bench/tb/run_tb.py --worker k): two rewrite_proxy.py
instances, each with its own port, ablation file and log, serve requests at the same time. Each
request is rewritten by its own proxy's ablation, and each log carries only its own run_id.

The upstream is a local fake Gemini endpoint (no network, no key): it records every body it gets
and answers with one SSE chunk carrying usage, so the proxies log as they do for real calls.
"""
import json, os, socket, subprocess, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROXY = os.path.join(ROOT, "bench", "proxy", "rewrite_proxy.py")
LEAN = json.load(open(os.path.join(ROOT, "bench", "arms", "all_lean.json")))


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def body(marker):
    return {"systemInstruction": {"parts": [{"text": "<identity>\nI</identity>\n<skills>\nS</skills>"}]},
            "contents": [{"role": "user", "parts": [{"text": marker}]}],
            "tools": [{"functionDeclarations": [{"name": "read_file", "description": "Reads a file."},
                                                {"name": "swarm", "description": "Runs a swarm."}]}],
            "generationConfig": {"maxOutputTokens": 65536}}


def test_two_proxies_keep_their_own_ablation_and_log(tmp_path):
    seen, lock = {}, threading.Lock()

    class Up(BaseHTTPRequestHandler):
        def do_POST(self):
            b = json.loads(self.rfile.read(int(self.headers["content-length"])))
            time.sleep(0.05)  # keep requests of both proxies in flight together
            with lock:
                seen[b["contents"][0]["parts"][0]["text"]] = b
            chunk = {"candidates": [{"content": {"role": "model", "parts": [{"text": "ok"}]}, "finishReason": "STOP"}],
                     "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 2}}
            out = b"data: " + json.dumps(chunk).encode() + b"\r\n\r\n"
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.send_header("content-length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a):
            pass

    up = ThreadingHTTPServer(("127.0.0.1", free_port()), Up)
    threading.Thread(target=up.serve_forever, daemon=True).start()
    workers = {"w1": {"run_id": "cnt-X1-tb_a-api_full-r1-1", "ab": {}},
               "w2": {"run_id": "cnt-X1-tb_b-api_all_lean-r1-2", "ab": LEAN}}
    procs = []
    try:
        for w, cfg in workers.items():
            d = tmp_path / w
            d.mkdir()
            (d / "ablation.json").write_text(json.dumps({"run_id": cfg["run_id"], **cfg["ab"]}))
            cfg.update(port=free_port(), log=d / "calls.jsonl")
            env = {**os.environ, "GEMINI_API_KEY": "fake-upstream-key", "PROXY_LOCAL_KEY": "sk-local-agy",
                   "UPSTREAM": f"http://127.0.0.1:{up.server_address[1]}", "PROXY_PORT": str(cfg["port"]),
                   "ABLATION_FILE": str(d / "ablation.json"), "PROXY_LOG": str(cfg["log"])}
            procs.append(subprocess.Popen([sys.executable, PROXY], env=env, stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL))
        for cfg in workers.values():
            for _ in range(100):
                try:
                    socket.create_connection(("127.0.0.1", cfg["port"]), timeout=1).close()
                    break
                except OSError:
                    time.sleep(0.1)

        def send(w, i):
            req = urllib.request.Request(
                f"http://127.0.0.1:{workers[w]['port']}/v1beta/models/gemini-4-neon:streamGenerateContent?alt=sse",
                data=json.dumps(body(f"{w}-{i}")).encode(),
                headers={"content-type": "application/json", "x-goog-api-key": "sk-local-agy"})
            urllib.request.urlopen(req, timeout=30).read()

        ts = [threading.Thread(target=send, args=(w, i)) for i in range(5) for w in workers]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
    finally:
        for p in procs:
            p.terminate()
            p.wait(10)
        up.shutdown()

    assert len(seen) == 10
    for i in range(5):
        full = [d["name"] for d in seen[f"w1-{i}"]["tools"][0]["functionDeclarations"]]
        lean = [d["name"] for d in seen[f"w2-{i}"]["tools"][0]["functionDeclarations"]]
        assert full == ["read_file", "swarm"]          # w1: no rewrite
        assert lean == ["read_file"]                   # w2: E2 rewrite drops swarm
        assert seen[f"w1-{i}"] == body(f"w1-{i}")      # w1 body passed through unchanged
        assert "<skills>" not in seen[f"w2-{i}"]["systemInstruction"]["parts"][0]["text"]
    for w, cfg in workers.items():
        recs = [json.loads(l) for l in open(cfg["log"])]
        assert len(recs) == 5
        assert {r["run_id"] for r in recs} == {cfg["run_id"]}
        assert sorted(r["call_index"] for r in recs) == list(range(5))
        assert all(r["usage"]["promptTokenCount"] == 10 for r in recs)
        assert all(("drop_tools" in r["applied"]) == (w == "w2") for r in recs)
        assert "fake-upstream-key" not in open(cfg["log"]).read()
