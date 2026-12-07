# Protocol: key-interpolated sub-harmonic amplitude for cycle interpolation

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`, which hashes this file, the model code, both runners, the tests and the lockfile into `results/freeze.json`. The evaluation seeds have not been generated, and the extension condition has not been run on any development or evaluation signal (`results/exposure-ledger.md`).

## Question

In Klassen's cycle interpolation model (MCM 2022), does an alternating parabolic sub-harmonic term whose amplitude is interpolated between key cycles reproduce the f0/2 band more closely than the paper's single constant amplitude, on signals whose sub-harmonic decays at a different rate from the harmonics?

## Hypothesis

Linear cycle interpolation replaces the alternating f0/2 part of non-key cycles by a slow blend, and the parabolic term restores it with amplitude alpha times the cycle peak. When the sub-harmonic decay differs from the harmonic decay, the true alpha changes over the signal, so one mean alpha leaves a 110 Hz band error that grows with the mismatch; an alpha kept at each key cycle and interpolated linearly follows the change. Prediction: the paired mean of |error, constant alpha| minus |error, key alpha| is at least 0.5 dB, with a 95% interval above 0, and it rises with |ln decay factor|.

## Data

Synthetic signals from `synth_signal(seed, family="drift")` in `src/spline_ci.py`: 60184 samples at 44100 Hz; harmonics 1 to 8 of 220 Hz with amplitudes uniform in [0.2, 1]/h and decay base_decay x (1 + 0.3h), base_decay uniform in [1, 3] per second; a 110 Hz component with relative amplitude uniform in [0.1, 0.4] and decay base_decay x factor, factor log-uniform in [1/3, 3]; all components in sine phase; white noise with standard deviation 1e-3; peak-normalized. No external data.

## Evaluation cohort

Seeds 0 to 73 (74 signals), fixed now. Development slice used before the seal: seeds 1000 to 1004 in both families, plus test seed 777777. No evaluation seed is used for anything before the run, and no seed is dropped after it.

## Methods

Reimplemented from the paper text, not from the author's code. Cycle ends: zero crossing of the piecewise linear signal closest to one period (44100/220 samples) after the previous end, starting at the first crossing. Each cycle is fit with a clamped C2 cubic spline, k = 47 subintervals, end coefficients 0, interpolating at the k - 1 interior breakpoints and the two end-subinterval midpoints. Fibonacci key schedule 0, 1, 2, 3, 5, 8, ... plus the last cycle (14 keys on about 300 cycles). Non-key coefficients by linear interpolation between keys; each rendered cycle rescaled to the original cycle's peak absolute value. Parabolic term: alpha_j x peak_j x (-1)^j x t(1 - t), written exactly in the cycle's B-spline basis and added to the coefficients before rescaling. Per-cycle alpha is the least-squares amplitude of t(1 - t) on cycle j, sign-corrected by (-1)^j and divided by the cycle peak.

- Control (paper): alpha_j = mean over all cycles of the per-cycle alpha (one float per signal).
- Extension: alpha_j = linear interpolation of the per-cycle alpha between key cycles (one float per key cycle).

## Control

The paper's constant-amplitude parabolic term on the same Fibonacci cycle interpolation, with the same cycle ends, coefficients, key cycles and normalization. It is equally informed in the sense that both arms read their amplitudes from the original signal; the control reads every cycle, the extension reads only key cycles, so the control has more information, not less.

## Primary endpoint

Per signal: E = |L_model(110 Hz) - L_orig(110 Hz)| in dB, with L the power in a 20 Hz band centred on 110 Hz from a Hann-windowed FFT of the whole signal. Endpoint: paired D = E_control - E_extension, mean over the 74 signals. Numerical target: mean D at least 0.5 dB with the bootstrap 95% interval above 0.

## Analysis plan

- Independent unit: one synthetic signal (one seed); the two arms are paired within a signal. No clustering.
- Estimate: mean D, 10000-sample bootstrap 95% interval with generator seed 20261202, and the t-based half-width as a cross-check.
- Sample size: on the development drift slice the control error E had sd 0.549 dB (n = 5). The paired sd of D is unmeasured, since the extension was not run before the seal; I assume twice the control sd, 1.097 dB. A 95% half-width of 0.25 dB then needs n = (1.96 x 1.097 / 0.25)^2 = 73.99, so 74. With n = 74 and sd 1.097 the minimum detectable effect at 80% power and two-sided 5% is 0.357 dB, under the 0.5 dB target.
- Discordant-pair floor: count signals with D > 0.25 dB and with D < -0.25 dB; the "helps" reading also needs at least 37 of 74 signals (half) with D > 0.25 dB.
- Tie: mean D within plus or minus 0.25 dB with the 95% interval inside that band.
- Inconclusive: any other result, for example a mean D between 0.25 and 0.5 dB, or an interval that crosses 0 while the mean is outside the tie band.
- Mechanism check: Spearman correlation between |ln factor| and D across the 74 signals; the hypothesis predicts rho above 0 with p below 0.05. A positive mean D without this correlation is reported as an improvement without mechanism support.
- No other seeds or tests. The only randomness is the signal seed and the bootstrap seed.

## Secondary measures

- On the same 74 drift signals, the 110 Hz and 220 Hz band changes for the basic model and for plain regular (m = 5), exponential and Fibonacci schedules with and without the constant term (all computed by `run_conditions`, reported descriptively).
- The data-fraction arithmetic from the paper's stated counts: (12 x 64 + 302)/60184 = 1.778% and (12 x 66 + 302)/60184 = 1.818%, against the printed 0.183%. Already computed on the development run; arithmetic only, no claim about which convention the author used.
- The 220 Hz band change for the extension, to check it does not trade f0 accuracy for sub-harmonic accuracy (reported, not tested).

## Costs

CPU only. The development run of 10 signals took 1.2 s; the evaluation of 74 signals with one extra condition is estimated at about 15 s (not measured). Disk: under 5 MB of results.

## Rerun tolerance

The pipeline is deterministic given the seeds (NumPy default_rng). A clean rerun from a fresh `uv sync --frozen` must give every per-signal value within 1e-9 dB and the same summary to the printed precision. A larger difference is a reproducibility failure and is reported as such.

## Failure handling

If the runner fails, the failed run directory, its receipt and log are kept, and the fix goes in `AMENDMENT-1.md` with a new run directory. If a signal yields a non-finite band level, it stays in the cohort and is reported as a failure of that arm on that signal (counted against the arm). The cohort, endpoint and thresholds are not changed after the seal.

## Validation scope

Synthetic sine-phase signals only, one f0 (220 Hz), one sub-harmonic (110 Hz), one spline size (k = 47), one key schedule for the primary test (Fibonacci). No recorded audio, no listening test, and no comparison against the author's JUCE program. A result here says how the two amplitude rules behave on this signal family; it does not say how they sound or how they behave on the paper's guitar sample.

## Unrun

- The evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_eval.py`
- A clean rerun from a fresh environment.
- Any check on the paper's guitar sample (unlicensed file; private use only, not planned).
- A literature search for later work on time-varying sub-harmonic amplitude.
