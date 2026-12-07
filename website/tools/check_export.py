"""Accept a case-card export only if every value matches the site's data.json and its provenance fields are intact.
Usage: python3 website/tools/check_export.py <export.json> [data.json]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASE_FIELDS = ["sub_decay_factor", "basic_dsub_db", "ci_fibonacci_dsub_db", "ci_fibonacci_parab_dsub_db",
               "ci_fibonacci_keyalpha_dsub_db", "basic_df0_db", "ci_fibonacci_df0_db", "ci_fibonacci_parab_df0_db", "ci_fibonacci_keyalpha_df0_db", "D_db"]


def main():
    exp = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    for k in ("schema", "package_version", "data_sha256"):
        if exp.get(k) != data.get(k):
            problems.append(f"{k} does not match data.json")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in data.json")
    if exp.get("kind") != "case-card":
        problems.append("kind is not case-card")
    by_seed = {s["seed"]: s for s in data["signals"]}
    cases = exp.get("cases", [])
    if not 1 <= len(cases) <= 2:
        problems.append(f"{len(cases)} cases, expected 1 or 2")
    for case in cases:
        src = by_seed.get(case.get("seed"))
        if src is None:
            problems.append(f"seed {case.get('seed')} is not in the cohort")
            continue
        for k in CASE_FIELDS:
            if case.get(k) != src[k]:
                problems.append(f"seed {case['seed']} field {k} does not match data.json")
        rank = sorted(by_seed, key=lambda s: by_seed[s]["D_db"]).index(case["seed"]) + 1
        if case.get("rank_by_D") != rank:
            problems.append(f"seed {case['seed']} rank_by_D {case.get('rank_by_D')} != {rank}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(cases)} cases)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
