"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "eval", "rows.jsonl")) if line.strip()]
    summary = json.load(open(os.path.join(PKG, "results", "eval", "summary.json")))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    for k, v in data["summary"].items():
        if summary.get(k) != v:
            problems.append(f"summary {k} differs from results/eval/summary.json")
    if len(data["signals"]) != len(rows):
        problems.append(f"{len(data['signals'])} signals projected, {len(rows)} rows in results")
    for s, r in zip(data["signals"], rows):
        for k, v in s.items():
            if k == "D_db":
                want = abs(r["ci_fibonacci_parab_dsub_db"]) - abs(r["ci_fibonacci_keyalpha_dsub_db"])
            elif k == "abs_ln_factor":
                want = abs(math.log(r["sub_decay_factor"]))
            else:
                want = r[k]
            if v != want:
                problems.append(f"seed {r['seed']} field {k} differs from rows.jsonl")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
