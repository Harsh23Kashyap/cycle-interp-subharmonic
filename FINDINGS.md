# Findings

Study of Klassen, "Spline Modeling of Audio Signals with Cycle Interpolation" (MCM 2022). Everything below comes from my reimplementation in NumPy and SciPy, run on synthetic signals. No recorded audio was used.

## Primary result: inconclusive, target missed

On 74 of 74 synthetic "drift" signals (seeds 0 to 73, 110 Hz component decaying at a different rate from the 220 Hz harmonics), an alternating parabolic sub-harmonic term whose amplitude is interpolated between key cycles had a mean absolute 110 Hz band error of 1.269 dB. The paper's constant amplitude (the control) had 1.752 dB on the same signals, with the same Fibonacci schedule of 14 key cycles.

- Mean paired difference D (control error minus extension error): 0.483 dB.
- Bootstrap 95% interval: 0.206 to 0.781 dB (10000 resamples, seed 20261202). The t-based half-width is 0.285 dB.
- Paired sd of D: 1.250 dB. The plan assumed 1.097 dB, so the interval came out wider than the planned 0.25 dB half-width.
- Signals where the extension was better by more than 0.25 dB: 31 of 74. The protocol required at least 37 of 74. Signals where the control was better by more than 0.25 dB: 17 of 74.

The registered target was a mean D of at least 0.5 dB with the interval above 0, plus at least 37 of 74 signals with D above 0.25 dB. The mean falls 0.017 dB short of 0.5 dB, and the discordant-pair count falls 6 signals short. Under the protocol's rules, a mean between 0.25 and 0.5 dB is inconclusive, so I report it as inconclusive. The interval excludes 0, but the registered test does not count that as a pass.

Mechanism check: across the 74 signals, D rises with how far the sub-harmonic decay departs from the base decay. The Spearman rho between |ln decay factor| and D is 0.365 (p 0.0014), which matches the direction the hypothesis predicted.

## Control and other conditions (descriptive, 74 signals)

Mean 110 Hz band change, model minus original, in dB:

- Basic per-cycle spline model: 0.000.
- Fibonacci cycle interpolation without the parabolic term: -25.1 (median -31.8).
- Fibonacci with the paper's constant parabolic term (control): -1.39.
- Fibonacci with the key-interpolated term (extension): -0.95.

Mean 220 Hz band change: 0.69 dB without the term, -0.08 dB for the control and 0.19 dB for the extension. The extension did not visibly trade f0 accuracy for sub-harmonic accuracy on this family. That comparison was reported, not tested.

## Baseline against the paper

Before the evaluation, the paper's qualitative claim reproduced on 5 development signals (seeds 1000 to 1004) with no sub-harmonic drift. The basic model changed the 110 Hz band by 0.0 dB. Plain Fibonacci interpolation lost 30.7 dB, and the constant parabolic term left 1.2 dB of loss. On 1 of the 5 signals, plain Fibonacci lost only 3.3 dB, so "markedly absent" held on 4 of 5 signals, not all 5. I did not diagnose that signal.

The paper states a data fraction of about 0.183% for a 12-key model. Taking the counts it gives (12 key cycles of 64 or 66 coefficients plus 302 normalization floats, over 60184 samples), I get 1.778% or 1.818%. The paper may count something differently, so I read this as a difference in counting convention I could not resolve, not as a confirmed error.

## Reproducibility

- The evaluation ran once, exit 0, 74 of 74 seeds, with 0 non-finite values.
- A separate validator recomputed every summary value within 1e-9 from the per-signal rows, regenerated each signal's parameters from its seed (74 of 74 matched), and rejected 6 of 6 planted corruptions.
- A same-environment rerun matched: 1628 float values compared, maximum difference 0.0. The protocol asks for a rerun from a fresh `uv sync --frozen`, and that rerun has not been done, so the rerun label is a same-environment clean rerun, not a fresh reproduction.

## What failed

- The 0.5 dB target: missed by 0.017 dB on the mean.
- The discordant-pair floor: 31 of 74 against 37 needed.
- The sample-size assumption: the paired sd was 1.250 dB, not the assumed 1.097 dB, so the planned precision of plus or minus 0.25 dB was not reached (t half-width 0.285 dB).

## Limits

- Synthetic sine-phase signals only, with one f0 (220 Hz), one sub-harmonic (110 Hz), one spline size (k = 47) and one key schedule for the primary test (Fibonacci).
- No listening test, no recorded audio, and no comparison against the author's JUCE program. The results describe how the two amplitude rules behave on this signal family, not how they sound.
- The paper says only that the parabolic amplitude is "borrowed from the spectrum of the original waveform". My least-squares estimate from the original cycles is one reading of that.
- PROTOCOL.md calls the 110 Hz amplitude "relative". The regenerated signals match only when it is read as the absolute amplitude before peak normalization. This is a wording error in the protocol and changes no number.
- The control reads every cycle and the extension reads only key cycles, so the extension had less information about the original signal, not more.
- I did not search later literature on time-varying sub-harmonic amplitude.

## Unrun

- Rerun from a fresh environment: `cd ./environment && uv sync --frozen`, then the PROTOCOL.md evaluation command into a new results directory.
- Any check on the paper's guitar sample (the file has no license, so it is limited to private use, and this check was not planned).
- A literature search for later work on time-varying sub-harmonic amplitude, including the author's 2024 and 2025 papers.
- A larger cohort sized with the measured paired sd of 1.250 dB.
