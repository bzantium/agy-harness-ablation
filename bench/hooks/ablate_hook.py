"""agy hook for ablations that need no request rewriting (they also work on the plan route).

    python3 ablate_hook.py pre|post   (stdin: agy's hook payload; stdout: the decision)

Config: hook_config.json next to this script's hooks.json (the hook runs with that folder as its
working directory). Keys:
  deny_tools:      [tool names]                 PreToolUse denies every call to them
  media_reads:     "deny_all" | "deny_non_target"  PreToolUse denies read_file on media files
                   (all of them, or those whose sha256 is not in keep_sha256)
  keep_sha256:     [hex digests of the task's input files]
  post_overwrite_media: true                    PostToolUse replaces a media read's result text
  deny_command_regex: "<regex>"                 PreToolUse denies run_command lines matching it
                   (page tasks, every arm: no agent-started browsers, so the only browser is the
                   one headless Chrome the runner starts for agy's browser subagent)
Every event is appended to hook_log.jsonl in the same folder (tool, path, decision; no content).
"""
import hashlib, json, os, re, sys, time

MEDIA = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".pdf", ".mp4", ".mov", ".webm", ".mp3", ".wav")
cfg = {}
if os.path.exists("hook_config.json"):
    cfg = json.load(open("hook_config.json"))


def sha(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None


def main():
    mode = sys.argv[1]
    p = json.load(sys.stdin)
    tc = p.get("toolCall") or {}
    name, args = tc.get("name"), tc.get("args") or {}
    path = args.get("Path") or args.get("AbsolutePath") or ""
    is_media = name == "read_file" and path.lower().endswith(MEDIA)
    out = {}
    if mode == "pre":
        cmd = args.get("CommandLine") or ""
        if name == "run_command" and cfg.get("deny_command_regex") and re.search(cfg["deny_command_regex"], cmd):
            out = {"decision": "deny", "reason": "Starting a browser or installing packages from the shell is disabled in this environment."}
        elif name in (cfg.get("deny_tools") or []):
            out = {"decision": "deny", "reason": f"The {name} tool is disabled in this environment."}
        elif is_media and cfg.get("media_reads") == "deny_all":
            out = {"decision": "deny", "reason": "Viewing image, PDF, video or audio files is disabled in this environment."}
        elif is_media and cfg.get("media_reads") == "deny_non_target" and sha(path) not in set(cfg.get("keep_sha256") or []):
            out = {"decision": "deny", "reason": "Viewing this file is disabled in this environment; only the task's input files can be viewed."}
    elif mode == "post" and is_media and cfg.get("post_overwrite_media"):
        out = {"overwriteResult": "[media content omitted: visual input unavailable]"}
    with open("hook_log.jsonl", "a") as f:
        f.write(json.dumps({"t": time.time(), "event": p.get("hookEventName"), "mode": mode,
                            "conv": p.get("conversationId"), "tool": name, "media": is_media,
                            "path_base": os.path.basename(path), "out": out}) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
