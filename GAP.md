# Gap

## Demonstrated

Klassen (MCM 2022) models an audio signal as one C2 cubic spline per zero-crossing cycle and then keeps only key cycles, filling the rest by linear interpolation of B-spline coefficients. On one guitar sample (60184 samples, f0 guess 220 Hz) the paper shows, as spectrum screenshots without numbers, that Fibonacci cycle interpolation with 15 key cycles keeps 220 Hz and its harmonics but loses the 110 Hz sub-harmonic (figure 2), and that adding an alternating parabolic term A(1 - t)t with one amplitude A brings the low band back (figure 3). It also states a data fraction of about 0.183% for a 12-key model. Quality is judged by ear and by screenshot; there is one sample and no metric.

## Reproducible here

The method is small enough to reimplement from the paper text in NumPy and SciPy (the author's Python code has no license and his own runs used JUCE). Synthetic signals with a known 110 Hz component give a measurable endpoint: band power at 110 Hz and 220 Hz, model minus original, in dB. On 5 development signals the paper's ordering reproduced (BASELINE_FIDELITY.md): plain Fibonacci lost 30.7 dB at 110 Hz on the mean, the parabolic term left 1.2 dB of loss, the basic model lost nothing.

## Weakness

The parabolic fix uses one amplitude A for the whole signal. A recorded sub-harmonic need not decay at the same rate as the harmonics, so its size relative to the cycle peak changes over time, and one A is then too large early or too small late. The paper does not test this case. Its one numeric claim is also unchecked: from the counts it states (12 key cycles of 64 or 66 coefficients plus 302 normalization floats over 60184 samples) I get 1.778% or 1.818%, about ten times the printed 0.183%. That is my arithmetic from its stated counts, not a confirmed error.

## Prior work

The paper itself names missing sub-harmonics as a "natural defect" and gives only the constant-A fix. Its future-work section mentions representing sub-harmonics as an open problem. I did not search later work at quick depth. The closest work already met in the reading is the paper's own section 4; I have not checked whether his 2024 or 2025 papers revisit the amplitude.

## Outcomes

- Useful: a key-interpolated amplitude (one extra float per key cycle) cuts the absolute 110 Hz error on signals with a drifting sub-harmonic by at least 0.5 dB on the mean, with the 95% interval above 0, and the gain grows with how far the sub-harmonic decay departs from the base decay.
- Tie: the paired mean difference lies within plus or minus 0.25 dB with its 95% interval inside that band; then the constant A is enough and the paper's cheaper fix stands.
- Failure: the extension is worse than the constant A by more than 0.25 dB, or the gain does not track the drift (no mechanism support).
