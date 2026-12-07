# Environment setup

On a fresh machine with uv installed (https://docs.astral.sh/uv/):

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs exactly what `uv.lock` records (Python 3.12, numpy 2.1.3, scipy 1.14.1, pytest 8.3.3) and fails instead of re-resolving. No data download, no network access at run time, no credentials.

Runs, from the package root:

- `environment/.venv/bin/python scripts/run_dev.py`: development slice (seeds 1000 to 1004); refuses to overwrite `results/dev/`.
- `environment/.venv/bin/python scripts/run_eval.py`: sealed evaluation (seeds 0 to 73); checks `results/freeze.json` first and refuses to overwrite `results/eval/`. The runner imports `prt.integrity` from the toolkit folder two levels above the package.
