#!/usr/bin/env bash
# Download the benchmark data and graders into .cache (never committed), pinned.
#   bash scripts/setup_data.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export UV_CACHE_DIR="$PWD/.cache/uv"
mkdir -p .cache/chartmimic/d .cache/design2code
# ChartMimic (Apache-2.0): data and its evaluators
if [ ! -d .cache/chartmimic/d/direct_600 ]; then
  curl -sL -o .cache/chartmimic/dataset-iclr.tar.gz \
    https://huggingface.co/datasets/ChartMimic/ChartMimic/resolve/main/dataset-iclr.tar.gz
  tar xzf .cache/chartmimic/dataset-iclr.tar.gz -C .cache/chartmimic/d ./direct_600 2>/dev/null
fi
[ -d .cache/chartmimic-gh ] || git clone -q https://github.com/ChartMimic/ChartMimic .cache/chartmimic-gh
git -C .cache/chartmimic-gh checkout -q 92ba5b97b908c607f630c3ffbb5043de9de62b76
# Design2Code (ODC-BY): the four reference pages and the placeholder image
REV=e2f61f6e9d9b5ee201b81d8e0ae4d37aa13f8f25
for f in rick.jpg 13302.html 13302.png 13312.html 13312.png 1565.html 1565.png 1493.html 1493.png; do
  [ -f .cache/design2code/$f ] || curl -sL -o .cache/design2code/$f https://huggingface.co/datasets/SALT-NLP/Design2Code/resolve/$REV/$f
done
# SlopCodeBench problems (Apache-2.0)
[ -d .cache/scb-problems ] || git clone -q https://github.com/gabeorlanski/scb-problems .cache/scb-problems
git -C .cache/scb-problems checkout -q 9cd9ca3
# Grader venvs (the agent used the same ones)
[ -x .cache/f1-venv/bin/python ] || { uv venv -q -p 3.11 .cache/f1-venv && uv pip install -q -p .cache/f1-venv/bin/python \
  matplotlib==3.8.4 numpy==1.26.4 pandas==2.1.4 scipy==1.12.0 seaborn==0.13.2 squarify==0.4.3 networkx==3.2.1 \
  python-dotenv==1.0.1 matplotlib-venn==0.11.10 pillow==13.0.0 scikit-image==0.22.0 colormath==3.0.0; }
# The SCB venv is installed (or topped up) from this pinned list on every run, then its lib/ is made
# read-only again so the agent cannot change it. toml: migrate_configs writes TOML (round 2).
[ -x .cache/scb-venv/bin/python ] || uv venv -q -p 3.12 .cache/scb-venv
chmod -R u+w .cache/scb-venv/lib
uv pip install -q -p .cache/scb-venv/bin/python \
  beautifulsoup4==4.15.0 cssselect==1.6.0 deepdiff==9.3.0 httpx==0.29.0 jsonschema==4.26.0 lxml==6.2.1 matplotlib==3.11.2 \
  numpy==2.5.5 pandas==3.1.2 pyarrow==27.0.0 pytest==9.2.0 pyyaml==6.0.5 requests==2.34.2 toml==0.10.2
chmod -R a-w .cache/scb-venv/lib
echo "data and graders ready in .cache/"
