# UI spec: cycle interpolation study site

## Audience and job
A reader who knows some signal processing, possibly the paper's author, who wants to see in two minutes what the paper modeled, what we rebuilt, and whether a key-interpolated sub-harmonic amplitude helped on our synthetic signals. Their job on the page: pick one synthetic signal, read its 110 Hz and 220 Hz band errors under each model, compare it with a second signal, and export a case card a script can check.

## Visual direction
The research object is a waveform cut into cycles, with a few key cycles kept and the rest filled in between them. The page borrows from a tape editor's splice log: a cream log sheet, a ruled left margin, entries in a typewriter-free serif, figures in a mono face aligned to a column, and a single blue grease-pencil accent that marks the key-interpolated (extension) result. The control series is drawn in graphite grey. Nothing glows, nothing is gradient.

## Type pairing
Charter headings and text, Avenir Next for labels and controls, Menlo for figures (tabular). Weights 400 and 600 only. Fallbacks: Georgia, system-ui, ui-monospace.

## Palette with contrast
Light: page #f6f4ef, text #1d2125, muted text #4a5157, rule #c9c4b8, accent #005f99, control grey #5c6166. Dark: page #15181b, text #e9e6df, muted #b4b8bc, accent #6cb8ea, control grey #a3a8ad. Every text and line pair is declared in palette.json and checked by QA (text 4.5:1, large text and lines 3:1).

## Spacing
4px base; steps 4, 8, 12, 16, 24, 32, 48. Log entries 16px apart, sections 48px. Reading column 68ch at most.

## Layout archetype
Splice-log split: on wide screens the question and the paper's result sit in the left column, the signal picker and its log entry on the right; below that, one measured chart across the full width, then disclosures. Below 900px everything stacks in one column.

## Signature visualisation
A paired-error ladder: one row per synthetic signal (74 rows), sorted by the paired difference D, with a graphite tick for the control's absolute 110 Hz error, a blue tick for the extension's, and a line joining them. The chosen signal's row is outlined. This is the one measured chart; values come from data.json, projected from validated rows.

## Control states
Buttons and selects at least 44px tall; focus ring 3px accent with 2px offset; hover is a surface step, pressed is a 1px inset; disabled at 55% opacity with a reason in text. The signal select and the compare select are native selects.

## Motion
One finite, user-started playback that steps the outline through the 74 rows of the ladder at 120ms a row, pausable, stopped when the tab is hidden, and replaced by a static jump to the last row under reduced motion. No other animation.

## Copy tone
Plain lab-notebook sentences with denominators. The first screen leads with the question and what the paper showed; the data-fraction arithmetic difference sits in the reproduction section, framed as a counting-convention difference we could not resolve.

## References used
- Tape editor splice logs and reel labels: the ruled margin and mono figure column.
- Edward Tufte's slopegraph and dot-dash plots: the two-tick ladder instead of bars.
- The paper's own figures of a waveform split into cycles: the decision to make cycles, not spectra, the motif.
- Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent, no uppercase tracked labels, muted grid.
