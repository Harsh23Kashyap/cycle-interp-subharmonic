# Exposure ledger

Every look at data before the seal, so the evaluation cohort stays unseen.

| Date | Seeds | Family | What was computed | Why |
|---|---|---|---|---|
| 2026-12-02 | 777777 | stationary | all conditions, printed | smoke test of the reimplementation; not in any cohort |
| 2026-12-02 | 777777 | stationary and drift | unit tests (basic model bands, presence of the extension key; extension value not printed or read) | tests |
| 2026-12-02 | 1000 to 1004 | stationary | all conditions except the extension | baseline fidelity |
| 2026-12-02 | 1000 to 1004 | drift | all conditions except the extension | discriminating-power check |

Evaluation seeds 0 to 73 were not generated or looked at before the seal. The extension condition was never run on development or evaluation seeds before the seal.
| 2026-12-02 | 0 to 73 | drift | all conditions including the extension, by the sealed runner (results/eval/) | the registered evaluation, after the seal |
