"""Independent validator for the sealed evaluation (results/eval/).

Reads only raw outputs and PROTOCOL.md definitions; does not import the package code.
Usage: validate_eval.py [rows.jsonl summary.json out.json]
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np
from scipy.stats import spearmanr

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, F0, N = 44100, 220.0, 60184
SEEDS = list(range(74))
BOOT_SEED, N_BOOT = 20261202, 10000
TOL = 1e-9


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def synth_params(seed):
    # PROTOCOL.md Data: base_decay U[1,3]; amplitudes U[0.2,1]/h for h=1..8; sub ratio U[0.1,0.4]; factor log-uniform [1/3,3]
    rng = np.random.default_rng(seed)
    base = rng.uniform(1.0, 3.0)
    amps = [rng.uniform(0.2, 1.0) / h for h in range(1, 9)]
    sub = rng.uniform(0.1, 0.4)
    fac = float(np.exp(rng.uniform(np.log(1 / 3), np.log(3))))
    noise = rng.normal(0.0, 1e-3, N)
    return base, amps, sub, fac, noise


def band_levels(seed):
    """L(110) and L(220) in dB, 20 Hz bands of a Hann-windowed FFT (PROTOCOL.md Primary endpoint), peak-normalized signal.

    PROTOCOL.md calls the 110 Hz amplitude "relative"; it is the unnormalized amplitude before peak normalization.
    """
    base, amps, sub, fac, noise = synth_params(seed)
    t = np.arange(N) / SR
    x = np.zeros(N)
    for h, a in enumerate(amps, start=1):
        x += a * np.exp(-base * (1 + 0.3 * h) * t) * np.sin(2 * np.pi * F0 * h * t)
    x += sub * np.exp(-base * fac * t) * np.sin(2 * np.pi * F0 / 2 * t)
    x += noise
    x = x / np.max(np.abs(x))
    spec = np.abs(np.fft.rfft(x * np.hanning(N))) ** 2
    fr = np.fft.rfftfreq(N, 1 / SR)
    lv = lambda f: 10 * np.log10(spec[(fr >= f - 10) & (fr <= f + 10)].sum())
    return lv(110.0), lv(220.0)


def summarise(rows):
    ctrl = np.abs([r["ci_fibonacci_parab_dsub_db"] for r in rows])
    ext = np.abs([r["ci_fibonacci_keyalpha_dsub_db"] for r in rows])
    d = ctrl - ext
    n = len(d)
    boot = d[np.random.default_rng(BOOT_SEED).integers(0, n, size=(N_BOOT, n))].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    rho, p = spearmanr(np.abs(np.log([r["sub_decay_factor"] for r in rows])), d)
    sd = d.std(ddof=1)
    return {"n": n, "control_abs_dsub_db_mean": ctrl.mean(), "extension_abs_dsub_db_mean": ext.mean(),
            "paired_D_mean_db": d.mean(), "paired_D_sd_db": sd, "paired_D_boot95": [lo, hi],
            "paired_D_t95_halfwidth_db": 1.96 * sd / math.sqrt(n),
            "n_extension_better_by_0p25": int((d > 0.25).sum()), "n_control_better_by_0p25": int((d < -0.25).sum()),
            "mechanism_spearman_absln_factor_vs_D": {"rho": rho, "p": p}}


def flat(d, pre=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(flat(v, pre + k + "."))
        elif isinstance(v, list):
            for i, x in enumerate(v):
                out[f"{pre}{k}[{i}]"] = x
        else:
            out[pre + k] = v
    return out


def validate(rows, summary, check_synth=True):
    checks = []
    add = lambda name, ok, detail="": checks.append({"name": name, "ok": bool(ok), "detail": detail})
    seeds = [r["seed"] for r in rows]
    add("cohort is seeds 0..73 in order, no duplicates", seeds == SEEDS, f"{len(seeds)} rows")
    add("all rows family drift", all(r["family"] == "drift" for r in rows))
    num = [v for r in rows for k, v in r.items() if isinstance(v, float)]
    add("all numeric values finite", all(math.isfinite(v) for v in num), f"{len(num)} values")
    add("14 Fibonacci keys per signal", all(r["n_keys_fibonacci"] == 14 for r in rows))
    if check_synth:
        bad = []
        lvl = []
        for r in rows:
            base, _, sub, fac, _ = synth_params(r["seed"])
            if max(abs(base - r["base_decay"]), abs(sub - r["sub_ratio"]), abs(fac - r["sub_decay_factor"])) > 1e-12:
                bad.append(r["seed"])
            l110, l220 = band_levels(r["seed"])
            lvl.append(max(abs(l110 - r["orig_sub_db"]), abs(l220 - r["orig_f0_db"])))
        add("signal parameters regenerate from seed (membership and identity)", not bad, f"mismatched seeds {bad}")
        add("original 110 and 220 Hz band levels recomputed from regenerated signal", max(lvl) < 1e-6,
            f"max abs diff {max(lvl):.3e} dB over {len(lvl)} signals")
    rec = summarise(rows)
    fr, fs = flat(rec), flat(summary)
    diffs = {k: (fr[k], fs.get(k)) for k in fr if fs.get(k) is None or abs(float(fr[k]) - float(fs[k])) > TOL}
    add("summary keys match", set(fr) == set(fs), "")
    add("every summary value recomputed within 1e-9", not diffs, json.dumps({k: [float(a), b] for k, (a, b) in diffs.items()}))
    lo, hi = rec["paired_D_boot95"]
    m = rec["paired_D_mean_db"]
    if m >= 0.5 and lo > 0 and rec["n_extension_better_by_0p25"] >= 37:
        verdict = "helps"
    elif abs(m) <= 0.25 and -0.25 <= lo and hi <= 0.25:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    return checks, rec, verdict


def corruptions(rows, summary):
    tests = []

    def run(name, r2, s2):
        checks, _, _ = validate(r2, s2)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in checks)})

    r = copy.deepcopy(rows); r[3], r[10] = r[10], r[3]
    run("reorder: swap rows of seeds 3 and 10", r, summary)
    r = copy.deepcopy(rows); r[5]["ci_fibonacci_keyalpha_dsub_db"] += 0.01
    run("score change: extension error of seed 5 plus 0.01 dB", r, summary)
    r = copy.deepcopy(rows); r[20] = copy.deepcopy(rows[19]); r[20]["seed"] = 20
    run("membership change: seed 20 row replaced by seed 19 values", r, summary)
    r = copy.deepcopy(rows); r = r[:-1]
    run("membership change: drop seed 73", r, summary)
    r = copy.deepcopy(rows); i = 7
    r[i]["ci_fibonacci_parab_dsub_db"], r[i]["ci_fibonacci_keyalpha_dsub_db"] = r[i]["ci_fibonacci_keyalpha_dsub_db"], r[i]["ci_fibonacci_parab_dsub_db"]
    run("label flip: control and extension swapped on seed 7", r, summary)
    s = copy.deepcopy(summary); s["paired_D_mean_db"] += 1e-6
    run("summary change: primary endpoint plus 1e-6 dB", rows, s)
    return tests


def main():
    a = sys.argv[1:]
    rows_p = a[0] if a else os.path.join(PKG, "results/eval/rows.jsonl")
    sum_p = a[1] if len(a) > 1 else os.path.join(PKG, "results/eval/summary.json")
    out_p = a[2] if len(a) > 2 else os.path.join(PKG, "results/extension-validation.json")
    if os.path.exists(out_p):
        sys.exit(f"refusing to overwrite {out_p}")
    rows = [json.loads(l) for l in open(rows_p)]
    summary = json.load(open(sum_p))
    checks, rec, verdict = validate(rows, summary)
    tests = corruptions(rows, summary)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    out = {"validator": "validate/validate_eval.py",
           "inputs": {os.path.relpath(p, PKG): sha(p) for p in (rows_p, sum_p, os.path.join(PKG, "PROTOCOL.md"))},
           "passed": passed, "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": float(rec["paired_D_mean_db"]),
                          "boot95": [float(x) for x in rec["paired_D_boot95"]],
                          "n_extension_better_by_0p25": rec["n_extension_better_by_0p25"],
                          "n_control_better_by_0p25": rec["n_control_better_by_0p25"],
                          "spearman_rho": float(rec["mechanism_spearman_absln_factor_vs_D"]["rho"]),
                          "spearman_p": float(rec["mechanism_spearman_absln_factor_vs_D"]["p"]),
                          "protocol_reading": verdict}}
    with open(out_p, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "recomputed": out["recomputed"],
                      "failed_checks": [c for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in tests if not t["rejected"]]}, indent=1))


if __name__ == "__main__":
    main()
