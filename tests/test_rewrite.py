"""C3: each rewrite changes only its target; an empty ablation leaves the body unchanged."""
import copy, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bench", "proxy"))
os.environ.setdefault("GEMINI_API_KEY", "unused")
import rewrite_proxy as rp  # noqa: E402

import base64, hashlib
TARGET = base64.b64encode(b"target-bytes").decode()
RENDER = base64.b64encode(b"render-bytes").decode()
TARGET_SHA = hashlib.sha256(b"target-bytes").hexdigest()
IMG = {"inlineData": {"data": TARGET, "mimeType": "image/png"}, "mediaResolution": {"level": "MEDIA_RESOLUTION_HIGH"}}


def body():
    def fr(i):
        return {"role": "model", "parts": [{"functionResponse": {"id": str(i), "name": "read_file",
                "parts": [copy.deepcopy(IMG)], "response": {"output": "Showing binary file"}},
                "mediaResolution": {"level": "MEDIA_RESOLUTION_HIGH"}}]}
    return {
        "systemInstruction": {"parts": [{"text": "<identity>\nI</identity>\n<skills>\nS</skills>\n<guidelines>\nG</guidelines>"}]},
        "contents": [{"role": "user", "parts": [{"text": "<USER_REQUEST>x</USER_REQUEST>"}]}, fr(1), fr(2),
                     {"role": "user", "parts": [{"text": "Error: A response attempt was discarded because ..."}]}],
        "tools": [{"functionDeclarations": [
            {"name": "read_file", "description": "Reads a file. Long text follows here.", "parameters": {"type": "object", "properties": {"Path": {"type": "string", "description": "The path. More words."}}}},
            {"name": "swarm", "description": "Runs a swarm. More."}]}],
        "generationConfig": {"maxOutputTokens": 65536, "thinkingConfig": {"thinkingLevel": "HIGH", "includeThoughts": True}},
    }


def test_empty_ablation_is_identity():
    b = body()
    out, applied = rp.rewrite(b, {"run_id": "x"})
    assert out == b and applied == []


def test_drop_tools_only_touches_tools():
    b = body()
    out, _ = rp.rewrite(b, {"drop_tools": ["swarm"]})
    assert [d["name"] for t, k in rp._decls(out) for d in t[k]] == ["read_file"]
    assert out["contents"] == b["contents"] and out["systemInstruction"] == b["systemInstruction"]


def test_short_descriptions_keep_names_and_types():
    out, _ = rp.rewrite(body(), {"tool_desc": "short"})
    rf = [d for t, k in rp._decls(out) for d in t[k]][0]
    assert rf["description"] == "Reads a file."
    assert rf["parameters"]["properties"]["Path"] == {"type": "string", "description": "The path."}


def test_drop_sections():
    out, _ = rp.rewrite(body(), {"system": {"drop_sections": ["skills"]}})
    t = rp._system_text(out)
    assert "<skills>" not in t and "<identity>" in t and "<guidelines>" in t


def _with_render(b, idx):
    b["contents"][idx]["parts"][0]["functionResponse"]["parts"][0]["inlineData"]["data"] = RENDER
    return b


def test_strip_media_all():
    out, _ = rp.rewrite(body(), {"strip_media": True})
    assert rp._count_media(out["contents"]) == 0
    assert "image omitted" in json.dumps(out["contents"][1])


def test_keep_target_keeps_rereads_and_strips_renders():
    # contents[1] = target, contents[2] = a re-read of the target: both kept
    out, _ = rp.rewrite(body(), {"strip_media": "keep_target", "keep_sha256": [TARGET_SHA]})
    assert rp._count_media(out["contents"]) == 2
    # a render first (as in a subagent's own screenshot), then the target: render stripped, target kept
    b = _with_render(body(), 1)
    out, _ = rp.rewrite(b, {"strip_media": "keep_target", "keep_sha256": [TARGET_SHA]})
    assert rp._count_media(out["contents"][1]) == 0 and rp._count_media(out["contents"][2]) == 1


def test_media_resolution_and_cap_and_plain_resend():
    out, applied = rp.rewrite(body(), {"media_resolution": "low", "max_output_tokens": 16000, "plain_resend": True})
    levels = {d["mediaResolution"]["level"] for d in rp._iter_dicts(out["contents"]) if "mediaResolution" in d}
    assert levels == {"MEDIA_RESOLUTION_LOW"}
    assert out["generationConfig"]["maxOutputTokens"] == 16000
    assert len(out["contents"]) == 3


def test_upstream_disconnect_becomes_503_and_is_logged(tmp_path, monkeypatch):
    """An upstream that closes the connection without answering: agy gets a 503 (which it resends),
    not a 500, and calls.jsonl records the event."""
    import asyncio
    from aiohttp.test_utils import TestClient, TestServer
    from aiohttp import web

    async def go():
        async def drop(reader, writer):  # read the request, then hang up with no response
            await reader.read(1024)
            writer.close()
        up = await asyncio.start_server(drop, "127.0.0.1", 0)
        port = up.sockets[0].getsockname()[1]
        monkeypatch.setattr(rp, "UPSTREAM", f"http://127.0.0.1:{port}")
        log, abl = tmp_path / "calls.jsonl", tmp_path / "ablation.json"
        abl.write_text(json.dumps({"run_id": "t-disconnect"}))
        monkeypatch.setattr(rp, "LOG", str(log))
        monkeypatch.setattr(rp, "ABLATION_FILE", str(abl))
        app = web.Application()
        app.router.add_route("*", "/{tail:.*}", rp.handle)
        async with TestClient(TestServer(app)) as cl:
            r = await cl.post("/v1beta/models/m:streamGenerateContent?alt=sse", json=body(),
                              headers={"x-goog-api-key": rp.LOCAL_KEY})
            status, js = r.status, await r.json()
        up.close()
        await up.wait_closed()
        return status, js, [json.loads(l) for l in log.read_text().splitlines()]

    status, js, recs = asyncio.run(go())
    assert status == 503 and js["error"]["status"] == "UNAVAILABLE"
    assert len(recs) == 1
    rec = recs[0]
    assert rec["event"] == "upstream_error" and rec["status"] == 503 and rec["run_id"] == "t-disconnect"
    assert "ServerDisconnectedError" in rec["upstream_error"] and rp.REAL_KEY not in json.dumps(rec)
