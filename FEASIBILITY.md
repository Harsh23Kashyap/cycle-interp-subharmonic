# Feasibility

Checked 2026-12-02 on this laptop (macOS 26.7.3, arm64).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv
- numpy 2.1.3, scipy 1.14.1, pytest 8.3.3, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (sha256 f46fb42d31b00ad2db268469cbc44436d552892f109f8fdb69646449ef202da5)

## Install commands used

```
cd environment
uv lock
uv sync
```

`uv sync` created `environment/.venv` (106 MB, not part of any release; recreate it from the lockfile).

## Inputs

- Paper PDF, revised version: https://azrael.digipen.edu/research/SplineModeling-Klassen-revised.pdf, sha256 6f32e5da6826633ecf989ef5fa6c8421ae6ea5638fcdea90f1a4c41feced0f9e (read only; nothing computed from it).
- Data: none downloaded. Every signal is generated from a seed by `synth_signal` in `src/spline_ci.py`.
- Author code: not used. https://github.com/mattjklassen/TorchAudioSplines has no license, so the method is reimplemented from the paper text.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 10 passed in 0.74 s (log `results/tests-preseal.log`; the first attempt with a wrong boundary test is kept as `results/tests-preseal-attempt1.log`).
- Smoke run on seed 777777: all conditions in under 1 s of CPU.
- Development run, 10 signals with every condition except the extension: 1.2 s (`results/dev/dev-summary.json`).
- Projected evaluation run, 74 signals with the extension added: about 15 s at the measured rate (estimate, not measured).
