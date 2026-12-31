# Key-interpolated sub-harmonic amplitude in spline cycle interpolation

[Open the interactive study](https://harsh23kashyap.github.io/cycle-interp-subharmonic/)

An independent study of Matt Klassen, "Spline Modeling of Audio Signals with Cycle Interpolation" (MCM 2022, Springer LNAI 13267, pp. 155 to 167). Not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

The paper models each zero-crossing cycle of an audio signal with a cubic spline, then rebuilds most cycles by interpolating spline coefficients between a few key cycles. Interpolation removes the f0/2 sub-harmonic, so the paper adds an alternating parabolic term whose amplitude is taken from the original spectrum and held constant.

## Question

When the sub-harmonic decays at a different rate from the rest of the note, does interpolating the parabolic term's amplitude between key cycles track the 110 Hz band better than the paper's constant amplitude?

## Finding: inconclusive, target missed

On 74 of 74 synthetic "drift" signals (seeds 0 to 73), with the same Fibonacci schedule of 14 key cycles:

- Control (the paper's constant amplitude): mean absolute 110 Hz band error 1.752 dB.
- Extension (key-interpolated amplitude): 1.269 dB.
- Mean paired difference D: 0.483 dB, bootstrap 95% interval 0.206 to 0.781 dB (10000 resamples).
- Signals with D above 0.25 dB: 31 of 74; 37 of 74 were required. Signals with D below -0.25 dB: 17 of 74.

The registered target was a mean D of at least 0.5 dB plus 37 of 74 signals above 0.25 dB. Both were missed, so under the protocol the result is inconclusive. The interval excludes 0, but the registered test does not count that as a pass. FINDINGS.md and CLAIMS.md give the other conditions and the details.

## What was reproduced, extended and built

- Reproduced (qualitative, 5 development signals, seeds 1000 to 1004): the basic model kept the 110 Hz band (0.0 dB change), plain Fibonacci interpolation lost 30.7 dB on average, and the constant parabolic term left 1.2 dB of loss. On 1 of the 5 signals plain Fibonacci lost only 3.3 dB.
- Not reproduced: the paper's data fraction of 0.183% for a 12-key model. Its stated counts give 1.778% or 1.818% in my reading; this may be a counting convention I could not resolve.
- Extended and measured: the key-interpolated amplitude, under a protocol frozen before the evaluation ran (PROTOCOL.md, results/freeze.json).
- Built: a static site (website/) with a signal inspector, a paired-error chart over all 74 signals and a case-card export.

## Evidence labels

- Reimplementation and evaluation: actual local execution, locally frozen.
- Validator: separately implemented local validation (74 of 74 signals regenerated from their seeds; 6 of 6 planted corruptions rejected).
- Rerun: clean rerun in the same locked environment, matched (1628 values, maximum difference 0.0). A rerun from a fresh `uv sync --frozen` is unrun, so nothing here is labelled fresh reproduced.
- Site: locally QA checked; awaiting deployment.

## Install and run

Requires uv (https://docs.astral.sh/uv/) and Python 3.12. Commands run from this folder.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python -B validate/validate_eval.py results/eval/rows.jsonl results/eval/summary.json "$(mktemp -d)/validation.json"
```

The evaluation (`scripts/run_eval.py`) and the rerun (`scripts/rerun_clean.py`) refuse to overwrite existing results; see scripts/README.md. The evaluation runner also imports a small integrity module from the toolkit folder two levels above this one.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the path the site is served under (default `./`).

## Limits

- Synthetic sine-phase signals only: one f0 (220 Hz), one sub-harmonic (110 Hz), one spline size (k = 47), one key schedule (Fibonacci) for the primary test.
- No recorded audio, no listening test, no comparison with the author's JUCE program.
- The paper says only that the parabolic amplitude is "borrowed from the spectrum of the original waveform"; the least-squares estimate here is one reading of that.
- The extension reads only key cycles while the control reads every cycle.
- The paired sd was 1.250 dB, not the planned 1.097 dB, so the planned precision of 0.25 dB was not reached.
- No search of later literature on time-varying sub-harmonic amplitude.

## Licenses and credits

Our code is MIT (LICENSE). The paper is cited, not copied. The author's repository has no license, so none of its code or audio is included; the method was reimplemented from the paper. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
