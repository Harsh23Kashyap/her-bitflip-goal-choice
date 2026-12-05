"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SEEDS = list(range(101, 108))
ARMS = ("final", "future")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def f2(x):
    return f"{x:.2f}"


def f3(x):
    return f"{x:.3f}"


def signed3(x):
    return f"{x:+.3f}"


def steps(n):
    return f"{n:,}"


def progress(arm, seed):
    path = os.path.join(PKG, "results", "extension", f"n16-{arm}-k1-s{seed}", "progress.jsonl")
    return [json.loads(line) for line in open(path) if line.strip()]


def seed_records():
    """Per seed: both arms' 10 checkpoints, endpoint and mean reward-0 share, and the paired difference."""
    analysis = json.load(open(os.path.join(PKG, "results", "extension-analysis.json")))
    detail = {row["seed"]: row for row in analysis["pairs_detail"]}
    records = []
    for seed in SEEDS:
        row = detail[seed]
        rec = {"seed": str(seed), "arms": {}}
        for arm in ARMS:
            rows = progress(arm, seed)
            assert len(rows) == 10, f"seed {seed} {arm}: {len(rows)} checkpoints"
            endpoint = sum(r["success"] for r in rows) / len(rows)
            assert abs(endpoint - row[f"auc_{arm}"]) < 1e-9, f"seed {seed} {arm}: endpoint differs from the analysis"
            rec["arms"][arm] = {
                "endpoint": f3(row[f"auc_{arm}"]),
                "reward0": f3(row[f"r0_{arm}"]),
                "checkpoints": [{"step": steps(r["step"]), "success": f2(r["success"]), "fill": r["success"]} for r in rows],
            }
        rec["diff"] = signed3(row["auc_future"] - row["auc_final"])
        records.append(rec)
    return records


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    analysis = json.load(open(os.path.join(PKG, "results", "extension-analysis.json")))
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "seeds": seed_records(),
        "summary": {
            "mean_diff": signed3(analysis["mean_diff"]),
            "ci_low": f"{analysis['ci95'][0]:+.5f}",
            "ci_high": signed3(analysis["ci95"][1]),
            "ci_low_fill": analysis["ci95"][0],
            "ci_high_fill": analysis["ci95"][1],
            "mean_fill": analysis["mean_diff"],
            "pairs": str(analysis["pairs"]),
            "verdict": analysis["verdict"],
        },
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
