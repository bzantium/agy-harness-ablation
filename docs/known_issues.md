# Known issues

- agy's browser subagent needs a debuggable Chrome at `$HOME/.config/google-chrome/DevToolsActivePort`.
  Chrome refuses remote debugging on what it takes for its default profile, so `bench/agy_run.py
  --chrome` starts one headless Chrome per run with its own HOME and `--user-data-dir` set to agy's
  path. Without it the subagent fails and agy falls back to shell commands.
- The proxy reads one active ablation from `.cache/proxy/ablation.json`: runs must not overlap.
- An injected HTTP 500 ends an agy run at once (`retryable: false`); real 500s from the API would do
  the same, so a run that ends with `AGY_ERROR ... 500` is kept as data and rerun once, recorded.
- `functionResponse.parts` accepts only media; a stripped image's note goes into `response.output`.
