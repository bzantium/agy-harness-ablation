"""The results pipeline end to end on CPU: harness -> raw JSON -> TSV -> AUTO tables."""
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_pipeline(tmp_path):
    """The committed raw cells and timelines rebuild every committed table byte for byte, on CPU."""
    import shutil
    work = tmp_path / "repo"
    for d in ("analysis", "bench", "docs"):
        shutil.copytree(ROOT / d, work / d, ignore=shutil.ignore_patterns("__pycache__"))
    (work / "results").mkdir()
    shutil.copytree(ROOT / "results" / "raw", work / "results" / "raw")
    tag = "agy164-2026-12-28"
    env = {**os.environ, "RUN_TAG": tag}
    tags = sorted(p.name for p in (ROOT / "results" / "raw").glob("agy164-*"))
    subprocess.run([sys.executable, "analysis/summary.py", *[f"results/raw/{t}" for t in tags]], cwd=work, env=env, check=True,
                   capture_output=True)
    subprocess.run([sys.executable, "analysis/why.py"], cwd=work, env=env, check=True, capture_output=True)
    built = sorted(p.name for p in (work / "results").glob("*.tsv"))
    assert "e1.tsv" in built and "why_a4_cutoffs.tsv" in built
    for name in built:
        assert (work / "results" / name).read_text() == (ROOT / "results" / name).read_text(), name
    home = os.path.expanduser("~")
    for p in (ROOT / "results").rglob("*.json"):
        text = p.read_text()
        assert home not in text and home.replace("/", "-") not in text, p  # no home paths, either form


def test_refresh_docs(tmp_path):
    sys.path.insert(0, str(ROOT / "analysis"))
    import summary

    doc = tmp_path / "results.md"
    doc.write_text("x\n<!-- AUTO:example -->\nold\n<!-- /AUTO:example -->\ny\n")
    summary.DOC = str(doc)
    assert summary.refresh_docs({"example": (["size"], [[1]])}) == ["example"]
    text = doc.read_text()
    assert "old" not in text and "| size |" in text and text.startswith("x\n")


def test_env_values_lose_paths(monkeypatch):
    sys.path.insert(0, str(ROOT / "bench"))
    import harness

    monkeypatch.setenv("XLA_FLAGS", "--xla_dump_to=/home/someone/dumps --xla_foo=true")
    monkeypatch.setenv("LIBTPU_INIT_ARGS", "--cache=~/x")
    env = harness.meta()["env"]
    assert env["XLA_FLAGS"] == "--xla_dump_to=<path> --xla_foo=true"
    assert env["LIBTPU_INIT_ARGS"] == "--cache=<path>"


def test_table_cells_stay_on_one_row():
    sys.path.insert(0, str(ROOT / "analysis"))
    import summary

    out = summary.md_table(["source", "error", "ms"], [["a", "line1\nline2 | x", 1234.5]])
    assert out.splitlines()[-1] == "| a | line1 line2 \\| x | 1,234.5 |"
