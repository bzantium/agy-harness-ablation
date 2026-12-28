"""C3: each rewrite changes only its target; an empty ablation leaves the body unchanged."""
import copy, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bench", "proxy"))
os.environ.setdefault("GEMINI_API_KEY", "unused")
import rewrite_proxy as rp  # noqa: E402

IMG = {"inlineData": {"data": "AAAA", "mimeType": "image/png"}, "mediaResolution": {"level": "MEDIA_RESOLUTION_HIGH"}}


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


def test_strip_media_all_and_after_first():
    out, _ = rp.rewrite(body(), {"strip_media": True})
    assert rp._count_media(out["contents"]) == 0
    assert "image omitted" in json.dumps(out["contents"][1])
    out, _ = rp.rewrite(body(), {"strip_media": "after_first"})
    assert rp._count_media(out["contents"][1]) == 1 and rp._count_media(out["contents"][2]) == 0


def test_media_resolution_and_cap_and_plain_resend():
    out, applied = rp.rewrite(body(), {"media_resolution": "low", "max_output_tokens": 16000, "plain_resend": True})
    levels = {d["mediaResolution"]["level"] for d in rp._iter_dicts(out["contents"]) if "mediaResolution" in d}
    assert levels == {"MEDIA_RESOLUTION_LOW"}
    assert out["generationConfig"]["maxOutputTokens"] == 16000
    assert len(out["contents"]) == 3
