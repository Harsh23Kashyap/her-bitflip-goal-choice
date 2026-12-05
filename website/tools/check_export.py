"""Check an exported seed record against the data file and the raw run logs. Exit 0 only if every value matches."""
import hashlib
import json
import os
import sys

WEBSITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(WEBSITE)
ARMS = ("final", "future")


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(WEBSITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def from_logs(seed):
    """Rebuild one seed's record from results/extension, independent of the projection."""
    arms = {}
    for arm in ARMS:
        path = os.path.join(PKG, "results", "extension", f"n16-{arm}-k1-s{seed}", "progress.jsonl")
        rows = [json.loads(line) for line in open(path) if line.strip()]
        arms[arm] = {"endpoint": sum(r["success"] for r in rows) / len(rows), "success": [f"{r['success']:.2f}" for r in rows], "steps": [f"{r['step']:,}" for r in rows]}
    return arms


def check_record(rec, problems, where):
    seed = rec.get("seed", "")
    if not seed.isdigit() or not os.path.isdir(os.path.join(PKG, "results", "extension", f"n16-final-k1-s{seed}")):
        problems.append(f"{where}: seed {seed!r} is not a cohort run")
        return
    logs = from_logs(seed)
    for arm in ARMS:
        a = rec["arms"][arm]
        if [c["success"] for c in a["checkpoints"]] != logs[arm]["success"]:
            problems.append(f"{where}: {arm} checkpoint successes differ from the run log")
        if [c["step"] for c in a["checkpoints"]] != logs[arm]["steps"]:
            problems.append(f"{where}: {arm} checkpoint steps differ from the run log")
        if a["endpoint"] != f"{logs[arm]['endpoint']:.3f}":
            problems.append(f"{where}: {arm} endpoint {a['endpoint']} != {logs[arm]['endpoint']:.3f}")
    diff = logs["future"]["endpoint"] - logs["final"]["endpoint"]
    if rec["diff"] != f"{diff:+.3f}":
        problems.append(f"{where}: difference {rec['diff']} != {diff:+.3f}")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    problems = []
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    digest = hashlib.sha256(body.encode()).hexdigest()
    if data.get("data_sha256") != digest:
        problems.append("data.json does not match its own sha256")
    if exp.get("data_sha256") != digest:
        problems.append("export data_sha256 does not match data.json")
    if exp.get("package_version") != data.get("package_version"):
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append(f"claim ids {exp.get('claim_ids')} not all in data.json")
    if exp.get("kind") != "seed-record":
        problems.append("kind is not seed-record")
    for key, where in (("record", "record"), ("compare_record", "compare_record")):
        rec = exp.get(key)
        if not isinstance(rec, dict):
            problems.append(f"{where} missing")
            continue
        check_record(rec, problems, where)
        stored = next((s for s in data["seeds"] if s["seed"] == rec.get("seed")), None)
        if stored != rec:
            problems.append(f"{where} differs from the seed in data.json")
    if exp.get("seed") != (exp.get("record") or {}).get("seed") or exp.get("compare_with") != (exp.get("compare_record") or {}).get("seed"):
        problems.append("seed labels do not match the records")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"(seed {exp.get('seed')}, compared with {exp.get('compare_with')})")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 website/tools/check_export.py <export.json>")
    sys.exit(main(sys.argv[1]))
