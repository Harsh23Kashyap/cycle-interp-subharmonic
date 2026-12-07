"""Sealed evaluation runner: drift family, seeds 0 to 73, control (constant amplitude) and extension (key-interpolated amplitude).

Usage: run_eval.py            check the seal, then run the worker under a gzip receipt
       run_eval.py --worker   compute rows and summary (called by the line above)
"""
import json
import math
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)

EVAL_SEEDS = list(range(0, 74))
OUT_DIR = os.path.join(PKG, "results", "eval")
BOOT_SEED = 20261202
N_BOOT = 10000


def check_seal_or_exit(pkg=PKG):
    from prt import integrity
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        sys.exit("no seal at results/freeze.json; refusing to run")
    changed = integrity.check_seal(pkg)
    if changed:
        sys.exit("seal check failed: " + "; ".join(changed))


def refuse_existing(out_dir):
    if os.path.exists(out_dir) and os.listdir(out_dir):
        sys.exit(f"refusing to overwrite results in {out_dir}")


def paired_summary(rows):
    import numpy as np
    ctrl = np.abs([r["ci_fibonacci_parab_dsub_db"] for r in rows])
    ext = np.abs([r["ci_fibonacci_keyalpha_dsub_db"] for r in rows])
    d = ctrl - ext
    n = len(d)
    rng = np.random.default_rng(BOOT_SEED)
    boot = d[rng.integers(0, n, size=(N_BOOT, n))].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    ln_factor = np.abs(np.log([r["sub_decay_factor"] for r in rows]))
    from scipy.stats import spearmanr
    rho, p = spearmanr(ln_factor, d)
    return {
        "n": n,
        "control_abs_dsub_db_mean": float(ctrl.mean()),
        "extension_abs_dsub_db_mean": float(ext.mean()),
        "paired_D_mean_db": float(d.mean()),
        "paired_D_sd_db": float(d.std(ddof=1)),
        "paired_D_boot95": [float(lo), float(hi)],
        "paired_D_t95_halfwidth_db": float(1.96 * d.std(ddof=1) / math.sqrt(n)),
        "n_extension_better_by_0p25": int(np.sum(d > 0.25)),
        "n_control_better_by_0p25": int(np.sum(d < -0.25)),
        "mechanism_spearman_absln_factor_vs_D": {"rho": float(rho), "p": float(p)},
    }


def worker():
    import spline_ci
    from prt import integrity
    refuse_existing(OUT_DIR)
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    with integrity.open_new(os.path.join(OUT_DIR, "rows.jsonl")) as f:
        for seed in EVAL_SEEDS:
            t0 = time.time()
            row = spline_ci.run_conditions(seed, family="drift", extension=True)
            row["seconds"] = round(time.time() - t0, 3)
            rows.append(row)
            f.write(json.dumps(row) + "\n")
            integrity.append_progress(os.path.join(OUT_DIR, "progress.jsonl"), {"seed": seed, "done": True})
    summary = paired_summary(rows)
    with integrity.open_new(os.path.join(OUT_DIR, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


def main():
    check_seal_or_exit()
    refuse_existing(OUT_DIR)
    from prt import integrity
    receipt = os.path.join(PKG, "results", "receipts", "eval-run.json.gz")
    if os.path.exists(receipt):
        sys.exit(f"refusing to overwrite {receipt}")
    os.makedirs(os.path.dirname(receipt), exist_ok=True)
    r = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--worker"], receipt,
                                   cwd=PKG, timeout=1800, inputs=[os.path.join(PKG, "src", "spline_ci.py")])
    print(r["stdout"])
    if r["returncode"] != 0:
        sys.exit(r["stderr"])


if __name__ == "__main__":
    worker() if "--worker" in sys.argv else main()
