"""Harbor agent: the pinned agy 1.6.4 inside a Terminal-Bench task container, on the API route.

    harbor run -p <tb4 tasks> -i <task> -a bench.tb.agent:AgyTBAgent --ak run_id=<id> ...

Adapted from gemini-harness-bench bench/harbor_agent.py (GHBAgent, the agy branch, used for its E5
runs). Same binary upload, flags, model, thinking level and fresh HOME per trial; what changed:

- API route instead of the plan quota: HOME holds only .gemini/antigravity-cli/settings.json with
  {"modelProvider": "gemini"}; no sign-in token files. GEMINI_API_KEY is the proxy's local
  placeholder (PROXY_LOCAL_KEY, default sk-local-agy) and GOOGLE_GEMINI_BASE_URL points at the
  rewriting proxy on 127.0.0.1:4100, which the container reaches through host networking
  (bench/tb/netpatch.sh). The real key stays in the host proxy's process.
- No hooks (bench/tb/README.md: Terminal-Bench tasks may need package installs).
- The proxy ablation and run id are set on the host, per trial, by bench/tb/run_tb.py; the agent
  only records the run id it was given.

The agent runs as Harbor's default agent user with HOME=/opt/aha/home, SHELL=/bin/bash, an empty
ZDOTDIR and the host CA bundle (SSL_CERT_FILE; some images ship none). Its stream goes to
/logs/agent/stream.jsonl, which Harbor copies back to the trial's agent/ folder.
"""
import json
import os
import shlex
from pathlib import Path

from harbor.agents.base import BaseAgent

AGY = os.environ.get("AHA_AGY", os.path.expanduser("~/.local/bin/agy"))
AGY_VERSION = "1.6.4"
MODEL = "gemini-4-neon"
PROXY = os.environ.get("AHA_CONTAINER_PROXY", "http://127.0.0.1:4100")
PROXY_KEY = os.environ.get("PROXY_LOCAL_KEY", "sk-local-agy")
G = "/opt/aha"
SETTINGS = {"modelProvider": "gemini"}


class AgyTBAgent(BaseAgent):
    def __init__(self, *args, run_id: str = "tb-probe", effort: str = "high", **kwargs):
        super().__init__(*args, **kwargs)
        self.aha_run_id, self.effort = run_id, effort

    @staticmethod
    def name() -> str:
        return "aha-agy"

    def version(self) -> str | None:
        return f"agy-{AGY_VERSION}"

    async def setup(self, environment) -> None:
        await environment.exec(f"mkdir -p {G}/bin {G}/home/.gemini/antigravity-cli {G}/zdotdir && chmod -R 777 {G}",
                               user="root")
        await environment.upload_file(AGY, f"{G}/bin/agy")
        await environment.upload_file("/etc/ssl/certs/ca-certificates.crt", f"{G}/ca.crt")
        st = Path(self.logs_dir) / "agy-settings.json"
        st.write_text(json.dumps(SETTINGS))
        await environment.upload_file(str(st), f"{G}/home/.gemini/antigravity-cli/settings.json")
        # Harbor uploads as root; the agent user must own its home.
        await environment.exec(f"chmod 755 {G}/bin/agy && chmod -R a+rwX {G}/home {G}/zdotdir", user="root")

    def _cmd_env(self, instruction: str, timeout: int):
        env = {"HOME": f"{G}/home", "SHELL": "/bin/bash", "TERM": "dumb", "NO_COLOR": "1", "LANG": "C.UTF-8",
               "ZDOTDIR": f"{G}/zdotdir", "SSL_CERT_FILE": f"{G}/ca.crt",
               "GEMINI_API_KEY": PROXY_KEY, "GOOGLE_GEMINI_BASE_URL": PROXY,
               "PATH": f"{G}/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"}
        cmd = [f"{G}/bin/agy", "-p", instruction, "--output-format", "stream-json", "--dangerously-skip-permissions",
               "--print-timeout", f"{timeout}s", "--model", f"{MODEL}-{self.effort}"]
        return cmd, env

    async def run(self, instruction, environment, context) -> None:
        timeout = int(os.environ.get("AHA_AGENT_TIMEOUT", "1800"))
        cmd, env = self._cmd_env(instruction, timeout)
        logs = str(self.environment_logs_dir)
        meta = {"run_id": self.aha_run_id, "harness": "agy", "version": AGY_VERSION, "effort": self.effort,
                "timeout_s": timeout, "settings": SETTINGS, "base_url": PROXY,
                "cmd": [c if c != instruction else "<prompt>" for c in cmd]}
        (Path(self.logs_dir) / "aha_meta.json").write_text(json.dumps(meta, indent=1))
        # `timeout -k` inside the container so agy and its children stop at the cap even if Harbor's
        # own timeout fires first; `env -i` so nothing from the image's exec env leaks in.
        shell = (f"mkdir -p {logs}; date +%s.%N > {logs}/t0; "
                 f"timeout -k 15 {timeout} env -i {' '.join(shlex.quote(f'{k}={v}') for k, v in env.items())} "
                 f"{' '.join(shlex.quote(c) for c in cmd)} < /dev/null > {logs}/stream.jsonl 2> {logs}/stderr.txt; "
                 f"echo $? > {logs}/rc; date +%s.%N > {logs}/t1")
        await environment.exec(f"bash -c {shlex.quote(shell)}", timeout_sec=timeout + 120)
