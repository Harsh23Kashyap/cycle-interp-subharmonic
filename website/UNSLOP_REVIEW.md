# Unslop review

Signs list: unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Reviewed on 2026-12-02 against the QA screenshots desktop-home.png, phone-text-250.png and tablet-text-200.png (3 opened, the cap for this stage).

## Signs found and fixed
- Charts: the axis caption "|error|" ran into the 0 dB tick label, and "D lowest" overlapped the first row. Fixed by moving the axis caption to its own line above the ticks, widening the left margin and leaving only bare numbers on the ticks.
- Numbers in mixed formats: values that round to zero showed as "+0.00" or "-0.00". Fixed so they show as "0.00".
- Spacing at 250% text on a phone: page padding, the ruled margin and auto hyphenation squeezed the reading column to about half the screen, with words broken mid-syllable. Fixed by capping padding with viewport units and turning hyphenation off for body text. After the fix the phone page height fell from 23637 px to 17489 px, so the column is wider. I did not open a fourth screenshot to look at it; QA's narrow-column and overflow checks pass.
- An earlier build had a squeezed h1 and an overflowing table at 250% text. Fixed by capping the h1 size and replacing the band table with a label/value list.

## Signs checked and absent
- Surfaces and color: one cream page, white cards with a hairline, one blue accent used for the extension tick, the extension figure and the primary button. No gradients, glows or blobs.
- Type: weights 400 to 600, no uppercase tracked labels, figures in Menlo with tabular numbers.
- Icons and emoji: none.
- Copy: no greeting, no exclamation marks, no hype words; every result carries its denominator.
- Components: one chart, two series (graphite and blue), muted grid.
- Motion: one user-started, finite step-through. It pauses on hidden tabs and is replaced by a static note under reduced motion.

## Left as is
- The ladder chart is tall (74 rows). Each row is one signal, and shortening it would hide signals.
