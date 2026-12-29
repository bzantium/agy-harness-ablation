"""The counted experiments: which cells run, on which route, with which arm. Frozen at Gate A
(archive/research-post/plan.md, round 2). bench/run_exp.py runs them.

Every run, on both routes, gets the same base hook config (COMMON): the shell may not start a
browser or install packages, so the only browser is the one headless Chrome the runner starts for
agy's browser subagent on page tasks, and every arm works with the same preinstalled Python.
An arm adds its own hook keys (plan route) or proxy rewrite (API route) on top.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = os.path.join(ROOT, "bench", "arms")
COMMON = {"deny_command_regex": r"(?i)\b(google-chrome|chromium|chrome|playwright|puppeteer|selenium|firefox|wkhtmlto\w*)\b"
                                r"|\bpip3?\s+install\b|\buv\s+(pip|add|venv|tool)\b|\bpython3?\s+-m\s+(pip|venv)\b"}
F1_TASKS = [t["task"] for t in json.load(open(os.path.join(ROOT, "bench", "f1", "tasks.json")))]
CHARTS = [t for t in F1_TASKS if t.startswith("f1_chart_")]
PAGES = [t for t in F1_TASKS if t.startswith("f1_page_")]
F2_PROBLEMS = ["l2m", "xjq", "mvvault", "database_migration"]  # seed 20261228: 2 Easy + 2 Medium
F2_CHECKPOINTS = (1, 3)
# Round 2 (archive/research-post/plan.md "Round 2 design"): the 4 problems above plus 6 more, checkpoints 1 to 4.
F2_R2 = F2_PROBLEMS + ["cfgpipe", "forge", "migrate_configs", "env_manager", "etl_pipeline", "recli"]
F2_R2_CHECKPOINTS = (1, 4)


def hooks(name):
    return {**COMMON, **json.load(open(os.path.join(ARMS, f"{name}.hooks.json")))}


def proxy(name):
    return json.load(open(os.path.join(ARMS, f"{name}.json")))


# arm name -> how to run it
ARM_DEFS = {
    # plan route (hooks only)
    "plan_full": {"route": "plan", "hooks": hooks("plan_full")},
    "plan_feedback_blind": {"route": "plan", "hooks": hooks("plan_feedback_blind")},
    "plan_blind": {"route": "plan", "hooks": hooks("plan_blind")},
    "plan_nobrowser": {"route": "plan", "hooks": hooks("plan_full"), "chrome": False},
    "plan_low": {"route": "plan", "hooks": hooks("plan_full"), "effort": "low"},
    # API route (proxy rewrites; the same base hooks)
    "api_full": {"route": "api", "hooks": dict(COMMON), "ablation": proxy("full")},
    "api_all_lean": {"route": "api", "hooks": dict(COMMON), "ablation": proxy("all_lean")},
    "api_cap8k": {"route": "api", "hooks": dict(COMMON), "ablation": proxy("cap8k")},
    "api_cap8k_plain": {"route": "api", "hooks": dict(COMMON), "ablation": proxy("cap8k_plain")},
    "api_inject_cut": {"route": "api", "hooks": dict(COMMON), "ablation": proxy("inject_cut")},
}

# rep_limit: task-name prefix -> last repeat run (scope review E1, journal round 4): pages and E1b stop
# after repeat 1 (no arm ever rendered a page), E2's chart arms after repeat 1, E7 after repeat 2.
EXPERIMENTS = {
    "E1": {"tasks": F1_TASKS, "arms": ["plan_full", "plan_feedback_blind", "plan_blind"], "rep_limit": {"f1_page_": 1}},
    "E1b": {"tasks": PAGES, "arms": ["plan_nobrowser"], "rep_limit": {"": 1}},          # vs E1 plan_full on the pages
    "E7": {"tasks": F2_PROBLEMS, "arms": ["plan_full", "plan_low"], "rep_limit": {"": 2}},
    "E2": {"tasks": CHARTS + F2_PROBLEMS, "arms": ["api_full", "api_all_lean"], "rep_limit": {"f1_": 1}},
    "E3": {"tasks": F2_PROBLEMS, "arms": ["api_cap8k", "api_cap8k_plain"]},
    "E4": {"tasks": ["xjq"], "arms": ["api_inject_cut"]},  # the fault map on a real task: one cut per checkpoint
    # Round 2 (RUN_TAG agy164-2026-12-29). checkpoints: F2 range for the experiment (default
    # F2_CHECKPOINTS); arm_reps: arm -> last repeat run for that arm.
    "X1": {"tasks": F2_R2, "arms": ["api_full", "api_all_lean"], "checkpoints": F2_R2_CHECKPOINTS,
           "arm_reps": {"api_full": 1, "api_all_lean": 1}},
    "X5": {"tasks": F2_R2, "arms": ["plan_full", "plan_low"], "checkpoints": F2_R2_CHECKPOINTS,
           "arm_reps": {"plan_full": 1, "plan_low": 2}},
}
