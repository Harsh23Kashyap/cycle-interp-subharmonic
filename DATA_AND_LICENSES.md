# Data and licenses

- Our code (src/, scripts/, tests/, validate/, website/ sources and build scripts): MIT, see LICENSE.
- Signals: synthetic, generated from integer seeds by src/spline_ci.py (seeds 0 to 73 for the evaluation, 1000 to 1004 for development). No recorded audio and no downloaded data are used, so no data license applies.
- Results in results/: produced by our code from those synthetic signals; MIT with the code.
- Paper: Matt Klassen, "Spline Modeling of Audio Signals with Cycle Interpolation", MCM 2022, Springer LNAI 13267, pp. 155 to 167. Cited only; no text, figure or file from it is included. The PDF is not redistributed here.
- Author repository: https://github.com/mattjklassen/TorchAudioSplines at commit 37f1bda8343a73548d9a84ae82d9dc2f8fcd5038 has no LICENSE file and no license statement (checked 2026-12-02). None of its code or audio, including guitarA445.wav, is included; the method was reimplemented from the paper text.
- Python dependencies (installed by uv from environment/uv.lock, not copied): numpy 2.1.3 (BSD-3-Clause), scipy 1.14.1 (BSD-3-Clause), pytest 8.3.3 (MIT).
- Site build dependencies (installed by npm from website/package-lock.json, not copied): Vite and TypeScript, see THIRD_PARTY_NOTICES.md.
