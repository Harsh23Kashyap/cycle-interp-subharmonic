# Claims

Every sentence and number intended for the site or the email. Evidence paths are relative to the package root.

## C1

On 74 of 74 synthetic drift signals, the key-interpolated parabolic amplitude had a mean absolute 110 Hz band error of 1.269 dB, against 1.752 dB for the paper's constant amplitude.

- Label: actual local execution
- Evidence: results/eval/summary.json#/extension_abs_dsub_db_mean, results/eval/summary.json#/control_abs_dsub_db_mean, results/eval/summary.json#/n
- Display values: 74, 1.269, 1.752, 110

## C2

Mean paired difference D: 0.483 dB, bootstrap 95% interval 0.206 to 0.781 dB, t-based half-width 0.285 dB.

- Label: actual local execution
- Evidence: results/eval/summary.json#/paired_D_mean_db, results/eval/summary.json#/paired_D_boot95, results/eval/summary.json#/paired_D_t95_halfwidth_db
- Display values: 0.483, 95, 0.206, 0.781, 0.285

## C3

The registered target was a mean D of at least 0.5 dB with at least 37 of 74 signals above 0.25 dB; the result is inconclusive under the protocol.

- Label: actual local execution
- Evidence: PROTOCOL.md#Analysis plan, results/eval/summary.json#/paired_D_mean_db
- Display values: 0.5, 37, 74, 0.25

## C4

Signals with the extension better by more than 0.25 dB: 31 of 74; with the control better by more than 0.25 dB: 17 of 74.

- Label: actual local execution
- Evidence: results/eval/summary.json#/n_extension_better_by_0p25, results/eval/summary.json#/n_control_better_by_0p25
- Display values: 31, 74, 17, 0.25

## C5

Paired sd of D was 1.250 dB, against the 1.097 dB the plan assumed.

- Label: actual local execution
- Evidence: results/eval/summary.json#/paired_D_sd_db, PROTOCOL.md#Analysis plan
- Display values: 1.250, 1.097

## C6

Spearman rho between |ln decay factor| and D: 0.365, p 0.0014.

- Label: actual local execution
- Evidence: results/eval/summary.json#/mechanism_spearman_absln_factor_vs_D
- Display values: 0.365, 0.0014

## C7

Mean 110 Hz band change on the 74 signals: basic model 0.000 dB, plain Fibonacci -25.1 dB (median -31.8), constant term -1.39 dB, key-interpolated term -0.95 dB.

- Label: actual local execution
- Evidence: results/eval/rows.jsonl
- Display values: 110, 74, 0.000, -25.1, -31.8, -1.39, -0.95

## C8

Mean 220 Hz band change: 0.69 dB without the term, -0.08 dB for the control, 0.19 dB for the extension.

- Label: actual local execution
- Evidence: results/eval/rows.jsonl
- Display values: 220, 0.69, -0.08, 0.19

## C9

On 5 development signals without drift, the basic model changed the 110 Hz band by 0.0 dB, plain Fibonacci lost 30.7 dB, and the constant parabolic term left 1.2 dB of loss; 1 of 5 signals lost only 3.3 dB.

- Label: actual local execution
- Evidence: results/dev/dev-summary.json, BASELINE_FIDELITY.md#Verdict
- Display values: 5, 110, 0.0, 30.7, 1.2, 1, 3.3

## C10

From the paper's stated counts (12 key cycles of 64 or 66 coefficients plus 302 floats over 60184 samples) the data fraction is 1.778% or 1.818%, against the printed 0.183%.

- Label: authored diagnostic
- Evidence: results/dev/dev-summary.json#/data_fraction_paper_counts
- Display values: 12, 64, 66, 302, 60184, 1.778, 1.818, 0.183

## C11

A separate validator recomputed every summary value within 1e-9, matched 74 of 74 seed parameters, and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json
- Display values: 1e-9, 74, 6

## C12

A same-environment rerun matched on 1628 float values with maximum difference 0.0; a rerun from a fresh uv sync --frozen is unrun.

- Label: clean rerun
- Evidence: results/rerun.json#/n_float_values_compared, results/rerun.json#/max_abs_row_difference
- Display values: 1628, 0.0

## C13

Signals: synthetic sine-phase, f0 220 Hz, sub-harmonic 110 Hz, k = 47, Fibonacci schedule with 14 key cycles, seeds 0 to 73.

- Label: locally frozen
- Evidence: PROTOCOL.md#Data, results/freeze.json
- Display values: 220, 110, 47, 14, 0, 73
