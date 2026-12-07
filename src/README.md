# src

`spline_ci.py`: the reimplementation of Klassen's cycle interpolation model in NumPy and SciPy. It finds zero-crossing cycles, fits each with a clamped C2 cubic spline (k = 47), interpolates coefficients between key cycles on a Fibonacci schedule, adds the alternating parabolic sub-harmonic term (constant or key-interpolated amplitude), and generates the synthetic signals from integer seeds.

This file is sealed in results/freeze.json; do not edit it. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package folder.
