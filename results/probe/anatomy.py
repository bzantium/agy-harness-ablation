"""Size of each system-prompt section and tool declaration in one captured agy request, and what
the lean rewrites leave. Reads a body dump (gitignored) and writes counts only.

    python results/probe/anatomy.py .cache/proxy/bodies/<run>/0000.json
"""
import copy, csv, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bench", "proxy"))
os.environ.setdefault("GEMINI_API_KEY", "unused")
import rewrite_proxy as rp  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
LEAN_SECTIONS = ["artifacts", "conversation_transcript", "slash_commands", "messaging", "subagents", "skills", "cli_overrides"]
MULTI_AGENT = ["swarm", "invoke_subagent", "define_subagent", "manage_subagents", "send_message", "run_workflow"]

body = json.load(open(sys.argv[1]))
text = rp._system_text(body)
rows = [{"section": m.group(1), "chars": len(m.group(0)), "in_lean": m.group(1) not in LEAN_SECTIONS}
        for m in re.finditer(r"<([a-z_]+)>.*?</\1>", text, re.S)]
rows.append({"section": "TOTAL", "chars": len(text), "in_lean": ""})
with open(os.path.join(OUT, "system_sections.tsv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t"); w.writeheader(); w.writerows(rows)

short, _ = rp.rewrite(body, {"tool_desc": "short"})
sd = {d["name"]: d for t, k in rp._decls(short) for d in t[k]}
trows = []
for t, k in rp._decls(body):
    for d in t[k]:
        trows.append({"tool": d["name"], "schema_chars": len(json.dumps(d)), "description_chars": len(d.get("description", "")),
                      "short_schema_chars": len(json.dumps(sd[d["name"]])), "multi_agent_or_background": d["name"] in MULTI_AGENT})
with open(os.path.join(OUT, "tools.tsv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(trows[0]), delimiter="\t"); w.writeheader(); w.writerows(trows)
print(len(text), sum(r["schema_chars"] for r in trows), sum(r["short_schema_chars"] for r in trows))
