"""Development-slice baseline and discriminating-power check (seeds 1000 to 1004). Runs before the seal."""
import json
import math
import os
import platform
import sys
import time

import numpy as np
import scipy

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import spline_ci  # noqa: E402

DEV_SEEDS = list(range(1000, 1005))
OUT_DIR = os.path.join(PKG, "results", "dev")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows_path = os.path.join(OUT_DIR, "dev-rows.jsonl")
    summary_path = os.path.join(OUT_DIR, "dev-summary.json")
    for p in (rows_path, summary_path):
        if os.path.exists(p):
            sys.exit(f"refusing to overwrite {p}")
    started = time.time()
    rows = []
    with open(rows_path, "x") as f:
        for family in ("stationary", "drift"):
            for seed in DEV_SEEDS:
                t0 = time.time()
                row = spline_ci.run_conditions(seed, family=family, extension=False)
                row["seconds"] = round(time.time() - t0, 3)
                rows.append(row)
                f.write(json.dumps(row) + "\n")
    stats = {}
    for family in ("stationary", "drift"):
        fam = [r for r in rows if r["family"] == family]
        keys = [k for k in fam[0] if k.endswith("_db") and ("dsub" in k or "df0" in k)]
        stats[family] = {}
        for k in keys:
            v = np.array([r[k] for r in fam])
            stats[family][k] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)),
                                "min": float(v.min()), "max": float(v.max())}
    drift = [r for r in rows if r["family"] == "drift"]
    control_abs = np.abs([r["ci_fibonacci_parab_dsub_db"] for r in drift])
    sd_ctrl = float(np.std(control_abs, ddof=1))
    n_needed = math.ceil((1.96 * sd_ctrl / 1.0) ** 2)
    summary = {
        "seeds": DEV_SEEDS,
        "n_rows": len(rows),
        "stats": stats,
        "drift_control_abs_dsub_db": {"mean": float(control_abs.mean()), "sd": sd_ctrl,
                                      "values": [float(v) for v in control_abs]},
        "precision_floor_db": 1.0,
        "n_for_ci_halfwidth_1db_from_control_sd": n_needed,
        "data_fraction_paper_counts": {
            "64_coefs": spline_ci.data_fraction(12, 64, 302, 60184),
            "66_coefs": spline_ci.data_fraction(12, 66, 302, 60184),
        },
        "seconds_total": round(time.time() - started, 3),
        "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
    }
    with open(summary_path, "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
