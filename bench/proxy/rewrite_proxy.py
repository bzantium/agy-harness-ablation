"""Rewriting proxy between agy (API-key route) and the Gemini API.

agy runs with modelProvider=gemini, GOOGLE_GEMINI_BASE_URL=http://127.0.0.1:<port> and a local
placeholder key. This proxy checks the placeholder, swaps in the real key (held only in this
process's environment, never logged), applies the active ablation to the request body, forwards
it, streams the response back unchanged (or injects a fault), and logs one JSON line per call.

The active ablation is read on every request from $ABLATION_FILE (JSON written by the run driver
before each run):
  {"run_id": "...", "drop_tools": ["swarm", ...], "tool_desc": "full"|"short",
   "system": {"drop_sections": ["artifacts", ...]} | {"replace_file": path},
   "max_output_tokens": 32000, "thinking_level": "HIGH",
   "fault": {"kind": "max_tokens"|"http500"|"safety", "call_index": 3}}
Missing keys mean "leave as agy sent it".

An upstream connection error (aiohttp ClientError, ServerDisconnectedError, a timeout) before the
response starts is logged with "event": "upstream_error" and returned to agy as HTTP 503.

Log lines (to $PROXY_LOG) hold counts, settings and usage only, never text. With $BODY_DIR set,
full request bodies (after rewriting) are dumped there for local inspection (gitignored).
"""
import asyncio, base64, copy, hashlib, json, os, re, time

from aiohttp import ClientError, ClientSession, ClientTimeout, web

UPSTREAM = os.environ.get("UPSTREAM", "https://generativelanguage.googleapis.com")
LOCAL_KEY = os.environ.get("PROXY_LOCAL_KEY", "sk-local-agy")
REAL_KEY = os.environ["GEMINI_API_KEY"]  # from the proxy's own environment only
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG = os.environ.get("PROXY_LOG", os.path.join(ROOT, ".cache", "proxy", "calls.jsonl"))
ABLATION_FILE = os.environ.get("ABLATION_FILE", os.path.join(ROOT, ".cache", "proxy", "ablation.json"))
BODY_DIR = os.environ.get("BODY_DIR")
_call_index = {}


def _ablation():
    try:
        with open(ABLATION_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def _decls(body):
    for t in body.get("tools") or []:
        if isinstance(t, dict):
            key = "functionDeclarations" if "functionDeclarations" in t else "function_declarations"
            if key in t:
                yield t, key


def _short(text, n=160):
    if not isinstance(text, str):
        return text
    first = re.split(r"(?<=[.!?])\s", text.strip(), maxsplit=1)[0]
    return first[:n]


def _shorten_schema(s):
    if isinstance(s, dict):
        return {k: (_short(v, 100) if k == "description" else _shorten_schema(v)) for k, v in s.items()}
    if isinstance(s, list):
        return [_shorten_schema(x) for x in s]
    return s


def _system_text(body):
    si = body.get("systemInstruction") or body.get("system_instruction") or {}
    return "".join(p.get("text", "") for p in si.get("parts") or [] if isinstance(p, dict))


def _set_system(body, text):
    key = "systemInstruction" if "systemInstruction" in body else "system_instruction"
    body[key] = {"parts": [{"text": text}]}


def drop_sections(text, names):
    for n in names:
        text = re.sub(rf"<{re.escape(n)}>.*?</{re.escape(n)}>\s*", "", text, flags=re.S)
    return text


MEDIA_KEYS = ("inlineData", "inline_data", "fileData", "file_data")


def _media_hash(part):
    m = part.get("inlineData") or part.get("inline_data") or {}
    try:
        return hashlib.sha256(base64.b64decode(m.get("data", ""))).hexdigest()
    except Exception:
        return None


def _strip_media(node, placeholder, keep=None):
    """Remove every media part, except parts whose decoded bytes hash into `keep` (a set of
    sha256 hex digests: the task's target files, which agy sends byte for byte). Inside a functionResponse the part is dropped and the note is
    appended to response.output (functionResponse.parts accepts only media); elsewhere the part
    becomes a text part with the note."""
    n = 0
    if isinstance(node, dict) and isinstance(node.get("functionResponse"), dict):
        fr = node["functionResponse"]
        media = [p for p in fr.get("parts") or [] if isinstance(p, dict) and any(k in p for k in MEDIA_KEYS)
                 and not (keep and _media_hash(p) in keep)]
        if media:
            fr["parts"] = [p for p in fr["parts"] if p not in media]
            if not fr["parts"]:
                fr.pop("parts")
            resp = fr.setdefault("response", {})
            resp["output"] = (str(resp.get("output", "")) + "\n" + placeholder).strip()
            node.pop("mediaResolution", None)
            n += len(media)
        return n
    if isinstance(node, list):
        for i, x in enumerate(node):
            if isinstance(x, dict) and any(k in x for k in MEDIA_KEYS):
                if keep and _media_hash(x) in keep:
                    continue
                node[i] = {"text": placeholder}
                n += 1
            else:
                n += _strip_media(x, placeholder, keep)
    elif isinstance(node, dict):
        for v in node.values():
            n += _strip_media(v, placeholder, keep)
    return n


def _count_media(node):
    if isinstance(node, list):
        return sum(_count_media(x) for x in node)
    if isinstance(node, dict):
        return (1 if any(k in node for k in MEDIA_KEYS) else 0) + sum(_count_media(v) for v in node.values())
    return 0


def rewrite(body, ab):
    body = copy.deepcopy(body)
    applied = []
    drop = set(ab.get("drop_tools") or [])
    if drop:
        for t, key in list(_decls(body)):
            t[key] = [d for d in t[key] if d.get("name") not in drop]
        applied.append("drop_tools")
    if ab.get("tool_desc") == "short":
        for t, key in _decls(body):
            for d in t[key]:
                d["description"] = _short(d.get("description", ""))
                for pk in ("parameters", "parametersJsonSchema"):
                    if pk in d:
                        d[pk] = _shorten_schema(d[pk])
        applied.append("tool_desc_short")
    sysab = ab.get("system") or {}
    if sysab:
        text = _system_text(body)
        if "replace_file" in sysab:
            with open(sysab["replace_file"]) as f:
                text = f.read()
        if sysab.get("drop_sections"):
            text = drop_sections(text, sysab["drop_sections"])
        _set_system(body, text)
        applied.append("system")
    if ab.get("strip_media"):
        # true: every media part; "keep_target": keep media whose bytes match a task target file
        # (keep_sha256), strip everything else (the agent's own renders and screenshots), in parent
        # and subagent requests alike.
        keep = set(ab.get("keep_sha256") or []) if ab["strip_media"] == "keep_target" else None
        n = _strip_media(body.get("contents") or [], ab.get("media_placeholder", "[image omitted: visual input unavailable]"), keep)
        if n:
            applied.append(f"strip_media:{n}")
        if keep:
            applied.append(f"kept_target:{sum(1 for d in _iter_dicts(body.get('contents') or []) if any(k in d for k in MEDIA_KEYS) and _media_hash(d) in keep)}")
    if ab.get("media_resolution"):
        lvl = "MEDIA_RESOLUTION_" + ab["media_resolution"].upper()
        n = 0
        for d in _iter_dicts(body.get("contents") or []):
            if isinstance(d.get("mediaResolution"), dict):
                d["mediaResolution"]["level"] = lvl
                n += 1
        if n:
            applied.append(f"media_resolution:{n}")
    if ab.get("plain_resend"):
        # Drop agy's injected recovery turn after a cut-off or blocked response, so the retry is a
        # plain resend of the same conversation.
        cs = body.get("contents") or []
        kept = [c for c in cs if not (c.get("role") == "user" and any(
            isinstance(p, dict) and str(p.get("text", "")).startswith("Error: A response attempt was")
            for p in c.get("parts") or []))]
        if len(kept) != len(cs):
            body["contents"] = kept
            applied.append(f"plain_resend:{len(cs) - len(kept)}")
    gc = body.setdefault("generationConfig", {})
    if ab.get("max_output_tokens"):
        gc["maxOutputTokens"] = int(ab["max_output_tokens"])
        applied.append("max_output_tokens")
    if ab.get("thinking_level"):
        gc.setdefault("thinkingConfig", {})["thinkingLevel"] = ab["thinking_level"]
        applied.append("thinking_level")
    return body, applied


def _iter_dicts(node):
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from _iter_dicts(v)
    elif isinstance(node, list):
        for x in node:
            yield from _iter_dicts(x)


def shape(body):
    contents = body.get("contents") or []
    parts = [p for c in contents if isinstance(c, dict) for p in c.get("parts") or [] if isinstance(p, dict)]
    names = [d.get("name") for t, k in _decls(body) for d in t[k]]
    return {
        "n_contents": len(contents),
        "n_function_calls_in_history": sum(1 for p in parts if "functionCall" in p),
        "n_media_parts": _count_media(contents),
        "media_mime": sorted({(p.get("inlineData") or p.get("inline_data") or {}).get("mimeType", "")
                              for p in _iter_dicts(contents) if "inlineData" in p or "inline_data" in p} - {""}),
        "tool_names": names,
        "tool_schema_chars": sum(len(json.dumps(d)) for t, k in _decls(body) for d in t[k]),
        "system_chars": len(_system_text(body)),
        "generationConfig": body.get("generationConfig"),
        "toolConfig": body.get("toolConfig"),
        "body_chars": len(json.dumps(body)),
        # agy's recovery turns in the history (an injected user turn after a discarded response)
        "recovery_turns": sum(1 for c in contents if isinstance(c, dict) and c.get("role") == "user"
                              for p in c.get("parts") or [] if isinstance(p, dict)
                              and str(p.get("text", "")).startswith("Error: A response attempt was")),
    }


def _usage_from_stream(raw):
    """Last usageMetadata and finishReason from an SSE or JSON response, plus emitted calls."""
    usage, finish, calls, text_chars = None, None, [], 0
    chunks = []
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith(b"data:"):
            chunks.append(line[5:].strip())
    if not chunks and raw.strip():
        try:
            j = json.loads(raw)
            chunks = [json.dumps(x).encode() for x in (j if isinstance(j, list) else [j])]
        except Exception:
            pass
    for c in chunks:
        try:
            j = json.loads(c)
        except Exception:
            continue
        usage = j.get("usageMetadata") or usage
        for cand in j.get("candidates") or []:
            finish = cand.get("finishReason") or finish
            for p in (cand.get("content") or {}).get("parts") or []:
                if "functionCall" in p:
                    calls.append(p["functionCall"].get("name"))
                if "text" in p and not p.get("thought"):
                    text_chars += len(p["text"])
    return usage, finish, calls, text_chars


FAULT_BODIES = {
    # A response cut at the output cap with no visible text and no call.
    "max_tokens": {"candidates": [{"content": {"role": "model", "parts": [{"text": "", "thought": True}]},
                                   "finishReason": "MAX_TOKENS"}],
                   "usageMetadata": {"promptTokenCount": 0, "candidatesTokenCount": 0}},
    "safety": {"candidates": [{"finishReason": "SAFETY"}], "usageMetadata": {"promptTokenCount": 0}},
}


async def handle(request):
    key = request.headers.get("x-goog-api-key") or request.query.get("key")
    if key != LOCAL_KEY:
        return web.Response(status=401, text="bad local key")
    ab = _ablation()
    run_id = ab.get("run_id")
    raw_in = await request.read()
    t0 = time.time()
    rec = {"t": t0, "run_id": run_id, "path": request.path, "method": request.method}
    body_out = raw_in
    is_gen = request.method == "POST" and "generatecontent" in request.path.lower()
    if is_gen and raw_in:
        try:
            body = json.loads(raw_in)
            rec["sent_by_agy"] = shape(body)
            body2, applied = rewrite(body, ab)
            rec["applied"] = applied
            if applied:
                rec["sent_upstream"] = shape(body2)
            body_out = json.dumps(body2).encode()
            idx = _call_index.get(run_id, 0)
            _call_index[run_id] = idx + 1
            rec["call_index"] = idx
            if BODY_DIR and run_id:
                d = os.path.join(BODY_DIR, run_id)
                os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, f"{idx:04d}.json"), "wb") as f:
                    f.write(body_out)
            fault = ab.get("fault") or {}
            if fault and fault.get("call_index") == idx:
                rec["fault"] = fault["kind"]
                _log(rec)
                if fault["kind"].startswith("http"):
                    code = int(fault["kind"][4:])
                    status = {429: "RESOURCE_EXHAUSTED", 500: "INTERNAL", 503: "UNAVAILABLE"}.get(code, "UNKNOWN")
                    return web.json_response({"error": {"code": code, "message": "injected", "status": status}}, status=code)
                fb = FAULT_BODIES[fault["kind"]]
                if "alt=sse" in request.query_string:
                    return web.Response(body=b"data: " + json.dumps(fb).encode() + b"\r\n\r\n", content_type="text/event-stream")
                return web.json_response(fb)
        except Exception as e:  # never block a run on logging
            rec["rewrite_err"] = repr(e)[:200]
    q = [(k, v) for k, v in request.query.items() if k != "key"]
    headers = {k: v for k, v in request.headers.items()
               if k.lower() not in ("host", "x-goog-api-key", "content-length", "accept-encoding")}
    headers["x-goog-api-key"] = REAL_KEY
    resp = None
    collected = bytearray()
    try:
        async with ClientSession(timeout=ClientTimeout(total=1800)) as s:
            async with s.request(request.method, UPSTREAM + request.path, params=q, data=body_out, headers=headers) as up:
                rec["status"] = up.status
                resp = web.StreamResponse()
                resp.set_status(up.status)
                for k, v in up.headers.items():
                    if k.lower() in ("content-type",):
                        resp.headers[k] = v
                await resp.prepare(request)
                async for chunk in up.content.iter_any():
                    collected.extend(chunk)
                    try:
                        await resp.write(chunk)
                    except ConnectionResetError:  # agy closed its side; not an upstream error
                        rec["event"] = "client_gone"
                        break
    except (ClientError, asyncio.TimeoutError) as e:
        # Upstream connection error (disconnect, reset, timeout). Before any byte went to agy it
        # becomes a 503 UNAVAILABLE, which agy resends (an unhandled exception here was a 500 and
        # ended the session). Mid-stream the status is already sent: log it and drop the
        # connection, so agy sees a broken stream rather than a short but clean one.
        rec.update({"event": "upstream_error", "upstream_error": f"{type(e).__name__}: {str(e)[:160]}",
                    "latency_s": round(time.time() - t0, 3)})
        if resp is None or not resp.prepared:
            rec["status"] = 503
            rec["returned"] = 503
            _log(rec)
            return web.json_response({"error": {"code": 503, "status": "UNAVAILABLE",
                                                "message": "upstream connection error (proxy)"}}, status=503)
        rec["event"] = "upstream_error_midstream"
        _log(rec)
        raise
    if rec.get("event") != "client_gone":
        await resp.write_eof()
    if is_gen:
        usage, finish, calls, text_chars = _usage_from_stream(bytes(collected))
        rec.update({"usage": usage, "finish": finish, "calls_out": calls, "text_chars": text_chars})
        if rec.get("status", 200) >= 400:
            rec["error"] = bytes(collected[:300]).decode("utf-8", "replace")
    rec["latency_s"] = round(time.time() - t0, 3)
    _log(rec)
    return resp


def _log(rec):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(json.dumps(rec, default=str) + "\n")


def main():
    app = web.Application(client_max_size=256 * 1024 * 1024)
    app.router.add_route("*", "/{tail:.*}", handle)
    web.run_app(app, host="127.0.0.1", port=int(os.environ.get("PROXY_PORT", "4100")), print=None)


if __name__ == "__main__":
    main()
