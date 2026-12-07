# scripts

Run from the package folder with the locked venv (`cd environment && uv sync --frozen`).

- `run_dev.py`: development slice, seeds 1000 to 1004, into results/dev/. Sealed.
- `run_eval.py`: the sealed evaluation, seeds 0 to 73, into results/eval/ with a gzip receipt. It checks results/freeze.json first and refuses to overwrite existing results. Sealed.
- `rerun_clean.py`: same-environment clean rerun into results/rerun/eval/, calling the sealed worker unchanged. Run with `PYTHONDONTWRITEBYTECODE=1` and `python -B`.

Both runners import `prt.integrity` from the toolkit folder two levels above the package. To rerun into a new folder without touching results/, see the fresh-rerun step in codex-tasks.json.
