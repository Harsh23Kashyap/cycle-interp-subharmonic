# Substance

## What an expert learns

On 74 synthetic signals whose 110 Hz sub-harmonic decays at a different rate from the harmonics, interpolating the parabolic term's amplitude between key cycles cut the mean 110 Hz error from 1.752 dB to 1.269 dB (paired mean 0.483 dB, 95% interval 0.206 to 0.781). The gain grew with the decay mismatch (rho 0.365), but it fell short of the registered 0.5 dB target, so the result is inconclusive.

## Strongest objection

The signals are synthetic sine-phase tones with a sub-harmonic whose decay was built to drift. The test family was chosen to expose exactly the weakness the extension fixes, so a 0.48 dB mean gain on that family says nothing about real recordings like the paper's guitar sample. It also says nothing about whether a listener could hear a difference below 1 dB.

## Auditor verdict

Accept. All 13 claims in claims.json trace to results files and recompute from them (the 110 Hz band means in C7 and C8 recomputed from the 74 rows in rows.jsonl). The result is reported as inconclusive with the missed 0.5 dB target and the 31 of 74 versus 37 needed count, which is what the protocol requires. Two limits stay open and are stated on the site and in FINDINGS.md: synthetic signals only, and the fresh `uv sync --frozen` rerun is unrun.
