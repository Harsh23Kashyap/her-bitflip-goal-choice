"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

PKG = project_data.PKG
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims projected, {len(claims)} in claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif (src["text"], src["label"], src["display_values"]) != (c["text"], c["label"], c["display_values"]):
            problems.append(f"claim {c['id']} differs from claims.json")
    if data["seeds"] != project_data.seed_records():
        problems.append("seed records differ from results/extension and results/extension-analysis.json")
    analysis = json.load(open(os.path.join(PKG, "results", "extension-analysis.json")))
    s = data["summary"]
    expect = {"mean_diff": f"{analysis['mean_diff']:+.3f}", "ci_low": f"{analysis['ci95'][0]:+.5f}", "ci_high": f"{analysis['ci95'][1]:+.3f}",
              "ci_low_fill": analysis["ci95"][0], "ci_high_fill": analysis["ci95"][1], "mean_fill": analysis["mean_diff"],
              "pairs": str(analysis["pairs"]), "verdict": analysis["verdict"]}
    for k, val in expect.items():
        if s.get(k) != val:
            problems.append(f"summary {k}: {s.get(k)!r} != {val!r}")
    shown = {"mean_diff": claims["C1"]["display_values"][3], "ci_low": claims["C3"]["display_values"][1], "ci_high": claims["C3"]["display_values"][2]}
    for k, val in shown.items():
        if s[k] != val:
            problems.append(f"summary {k} {s[k]} is not the claim display value {val}")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
