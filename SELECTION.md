# Paper selection

Speed-first selection: at most two candidates, and the first that passes the feasibility gate wins. Both candidates come from the paper list on https://azrael.digipen.edu/research/ (checked 2026-12-02).

## Candidate 1: Spline Modeling of Audio Signals with Cycle Interpolation

- Venue and year: MCM 2022 (Mathematics and Computation in Music, Atlanta, June 2022), Springer LNAI 13267, pp. 155 to 167
- Authors: Matt Klassen, sole author; affiliation printed as DigiPen Institute of Technology, Redmond, WA (author block of the PDF)
- Open-access URL: https://azrael.digipen.edu/research/SplineModeling-Klassen-revised.pdf (revised version, 12 pages, sha256 6f32e5da6826633ecf989ef5fa6c8421ae6ea5638fcdea90f1a4c41feced0f9e)
- Code: https://github.com/mattjklassen/TorchAudioSplines at commit 37f1bda8343a73548d9a84ae82d9dc2f8fcd5038. The repository has no LICENSE file, and a text search of every file found no license statement (2026-12-02). The paper says its own runs used a JUCE implementation, not this Python code. So the code stays out of public files, and the mechanism is reimplemented from the paper in NumPy and SciPy: a C2 cubic interpolating spline per zero-crossing cycle, then linear interpolation of B-spline coefficients between key cycles.
- Data: the paper's reference example is a 1.37 s guitar pluck (60184 samples). The repository holds a file named guitarA445.wav, but with no license it is private-use only. The primary experiment uses synthetic almost-periodic signals with a known sub-harmonic, which need no download and carry no license restriction.
- Feasibility gate:
  - Authorship: pass (sole author, his affiliation)
  - Access: pass (PDF on his DigiPen research page)
  - Artifact: pass through reimplementation (pip packages numpy and scipy; author code unlicensed, private only)
  - Data: pass (synthetic signals)
  - Compute fit: pass. Each cycle is one linear solve of size k+1 with k up to about 63, and a signal has about 300 cycles. Estimated under 1 minute per run on a CPU laptop, so a run plus its clean rerun fits the 30 minute budget (estimate, not measured).
  - Scale: pass. The claims (sub-harmonic missing under cycle interpolation, data fraction of the model) are stated for one 1.37 s sample and show at that size.
- Substance scores: scientific value 16/30, centrality 22/25 (his sole-author line of work, continued in his 2024 and 2025 papers), headroom 14/20 (the paper reports spectra as screenshots only; its one data-fraction number, 0.183%, does not follow from the counts it states in my reading), scale invariance 12/15, application and fit 7/10. Total 71/100.

## Candidate 2: Parsimonious voice-leading in just intonation and hexatonic-like cycles

- Venue and year: MCM 2026, Bard College, New York, June 2026
- Authors: Matt Klassen, sole author (per the research page listing; author block not checked)
- Open-access URL: https://azrael.digipen.edu/research/Klassen_hexatonic.pdf (20 pages, sha256 6c1f1e5ae7ed074162cad97515f05d992e4fac9c468587e4dcc8fde9b8e12d3a)
- Code and data: none listed on the research page
- Feasibility gate: not run, because Candidate 1 passed first and the speed-first rule takes the first that passes.
- Substance scores: not scored, for the same reason.

## Chosen paper

Chosen paper: Candidate 1, "Spline Modeling of Audio Signals with Cycle Interpolation" (Klassen, MCM 2022). It won because it passed the gate first, it is his sole-author work, and its claims can be tested with a small NumPy and SciPy experiment on synthetic signals, which matches the preference for a numerical claim on synthetic instances.
