# Baseline fidelity

Written 2026-12-02 before any baseline run. The Verdict section is appended after the development run.

## Reported

Klassen, "Spline Modeling of Audio Signals with Cycle Interpolation", MCM 2022, section 4 and figures 1 to 3 (pages 8 and 9 of the revised PDF):

- Figure 1: spectrum of the reference guitar sample (60184 samples, 44100 Hz), analysed with f0 = 220 Hz.
- Figure 2: model with Fibonacci cycle interpolation and 15 key cycles. "The frequency guess 220 Hz and higher harmonics are well represented", and "the sub-harmonic 110 Hz is markedly absent".
- Figure 3: the same model with the alternating parabolic term A(1 - t)t added; the low band returns.
- Section 2: the basic model (every cycle kept, k = 47) has "no obviously noticeable artifacts".

The paper gives no dB values. The figures are Audacity screenshots without readable axis values at the resolution viewed. There are no released outputs, logs or checkpoints, so this baseline cannot be a replay of released outputs. It is the smallest run that can show the reported ordering.

## Ours

- Signal: synthetic, not the guitar sample. Decaying harmonics 1 to 8 of 220 Hz plus a 110 Hz component at a random relative amplitude in [0.1, 0.4], all in sine phase, white noise at standard deviation 1e-3, 60184 samples at 44100 Hz (`src/spline_ci.py`, `synth_signal`).
- Code: my NumPy and SciPy reimplementation of the paper's method, not the author's JUCE program and not the unlicensed Python repository.
- Cycle ends: zero crossing closest to one period after the previous end, as in the paper. Cycle lengths are kept per cycle (the paper's constant-length option is not used).
- Spline: k = 47 for every condition (the paper uses k = 47 for the basic model and k = 63 for one later example).
- Fibonacci schedule: my rule gives 0, 1, 2, 3, 5, 8, ... plus the last cycle. On about 300 cycles that is 14 keys; the paper's text lists 14 keys for 302 cycles but its figure 2 caption text says 15.
- Normalization: each interpolated cycle is rescaled to the original cycle's maximum absolute value, as in the paper.
- Parabolic term: one relative amplitude per signal, estimated by least squares from the original cycles (the paper says only that A is "borrowed from the spectrum of the original waveform").
- Measure: Hann-windowed FFT of the whole signal; band power within 10 Hz of 110 Hz (sub) and of 220 Hz (f0), as model level minus original level in dB.
- Development slice: seeds 1000 to 1004 (5 signals). These seeds are never used for evaluation.

## Tolerance

Stated before running. The baseline matches the paper if, on the mean over the 5 development signals:

1. Basic model: sub band and f0 band each within 0.5 dB of the original.
2. Fibonacci cycle interpolation: sub band at least 6 dB below the original ("markedly absent"), and f0 band within 1 dB ("well represented").
3. Ordering of the sub band: basic above Fibonacci with parabolic term above Fibonacci without it.

If item 2 fails, the paper's central qualitative claim is not reproduced on these signals and the study reports that, rather than changing the signal until it appears.

## Verdict

Run 2026-12-02 on development seeds 1000 to 1004, `scripts/run_dev.py` under `prt heavy`, 1.2 s total. Outputs: `results/dev/dev-rows.jsonl`, `results/dev/dev-summary.json`, log `results/dev-run.log`. Label: actual local execution.

Stationary family, mean over 5 signals (sd in brackets), model minus original in dB:

| Condition | Sub band (110 Hz) | f0 band (220 Hz) |
|---|---|---|
| Basic model | 0.000 (0.001) | -0.001 (0.001) |
| Fibonacci, 14 keys | -30.7 (19.6) | +0.47 (0.69) |
| Fibonacci with parabolic term | -1.21 (1.21) | -0.46 (0.66) |
| Exponential, 11 keys | -32.6 (18.6) | +0.01 (1.51) |
| Regular m = 5, 61 keys | -21.3 (12.0) | +0.59 (0.18) |

Within tolerance on all three items: basic within 0.5 dB on both bands; Fibonacci sub band -30.7 dB (limit -6 dB) and f0 band +0.47 dB (limit 1 dB); ordering basic (0.0) above parabolic (-1.2) above plain Fibonacci (-30.7). One of 5 signals (seed 1000) lost only 3.3 dB under plain Fibonacci, so "markedly absent" holds on the mean and on 4 of 5 signals, not on every signal. I did not diagnose seed 1000 at quick depth; fast decay putting most energy in the early key cycles is one untested explanation. Cycle detection starts at the first detected zero crossing, which in the test signal I checked fell 153 samples in, inside the first true period; cycle ends lock onto the true boundaries from the third end onward.
