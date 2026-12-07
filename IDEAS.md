# Ideas

## Candidates

1. Key-interpolated sub-harmonic amplitude. Estimate the alternating amplitude on each key cycle and interpolate it linearly between keys, the same way the coefficients are interpolated. Cost: one float per key cycle (14 extra floats for a Fibonacci model on 300 cycles). Test on synthetic signals whose 110 Hz component decays at a different rate from the harmonics.
2. Quantify the sub-harmonic loss per key schedule. Measure the 110 Hz band loss in dB for regular, exponential and Fibonacci schedules on many synthetic signals, and test whether front-loaded schedules (Fibonacci, exponential) lose less on fast-decaying signals because their keys sit where the energy is.
3. Check the 0.183% data-fraction figure against the counts the paper states, and report the fraction for each counting convention.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, Klassen, "Spline Modeling of Audio Signals with Cycle Interpolation", MCM 2022 (https://azrael.digipen.edu/research/SplineModeling-Klassen-revised.pdf), whose section 4 gives the constant-amplitude parabolic fix that candidate 1 varies. Whether his later papers already use a time-varying amplitude is unchecked.

## Chosen hypothesis

Candidate 1. Mechanism: under linear cycle interpolation the alternating f0/2 part of each non-key cycle is replaced by a slow blend, and the parabolic term puts it back with amplitude alpha times the cycle peak. If the sub-harmonic decays at a rate different from the harmonics, the true alpha changes over the signal, so a single mean alpha leaves an error that grows with the decay mismatch, while an alpha interpolated between key cycles follows the change.

Predictions that can be told apart, on the drift family (sub-harmonic decay factor log-uniform in [1/3, 3]):
- Extension helps: paired mean of |error constant A| minus |error key A| at 110 Hz is at least 0.5 dB with a 95% interval above 0, and the Spearman correlation between |ln decay factor| and the paired difference is positive.
- Tie: paired mean within plus or minus 0.25 dB with the interval inside that band.
- Extension hurts: paired mean below -0.25 dB.

Candidates 2 and 3 go in as secondary measures because they cost no extra runs.
