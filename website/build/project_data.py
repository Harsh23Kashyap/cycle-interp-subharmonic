"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")

# Row fields shown per signal. dsub is the 110 Hz band change, df0 the 220 Hz band change, model minus original, in dB.
ROW_FIELDS = ["seed", "sub_decay_factor", "basic_dsub_db", "ci_fibonacci_dsub_db", "ci_fibonacci_parab_dsub_db",
              "ci_fibonacci_keyalpha_dsub_db", "basic_df0_db", "ci_fibonacci_df0_db", "ci_fibonacci_parab_df0_db", "ci_fibonacci_keyalpha_df0_db"]
SUMMARY_FIELDS = ["n", "control_abs_dsub_db_mean", "extension_abs_dsub_db_mean", "paired_D_mean_db", "paired_D_boot95",
                  "n_extension_better_by_0p25", "n_control_better_by_0p25"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "eval", "rows.jsonl")) if line.strip()]
    summary = json.load(open(os.path.join(PKG, "results", "eval", "summary.json")))
    signals = []
    for r in rows:
        s = {k: r[k] for k in ROW_FIELDS}
        s["D_db"] = abs(r["ci_fibonacci_parab_dsub_db"]) - abs(r["ci_fibonacci_keyalpha_dsub_db"])
        s["abs_ln_factor"] = abs(math.log(r["sub_decay_factor"]))
        signals.append(s)
    mean_d = sum(s["D_db"] for s in signals) / len(signals)
    assert abs(mean_d - summary["paired_D_mean_db"]) < 1e-9, "row D does not reproduce the validated mean"
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "summary": {k: summary[k] for k in SUMMARY_FIELDS},
            "signals": signals}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
