"""Compare the clean rerun in results/rerun-clean/ with the first execution, by the PROTOCOL.md rerun rule.

Rule: every run's endpoint within 0.02 of the first execution and the verdict unchanged. Exact equality of
every checkpoint value is recorded as well, because the protocol expected identical numbers but had not checked.
"""
import json
import os
import sys

from validate_extension import EXPECTED, PKG, check, load, recompute, sha256

ROOT = os.path.join(PKG, "results", "rerun-clean")
ENDPOINT_TOL = 0.02
TIMING = {"wall_s", "wall_seconds", "seconds"}
COMMANDS = [
    "cd ../../toolkit && python3 -m prt heavy -- "
    "./environment/.venv/bin/python -B "
    "./scripts/rerun_clean.py",
    "cd . && "
    "PYTHONPYCACHEPREFIX=/nonexistent-pyc environment/.venv/bin/python -B validate/compare_rerun.py",
]


def strip(obj):
    if isinstance(obj, dict):
        return {k: strip(v) for k, v in obj.items() if k not in TIMING}
    if isinstance(obj, list):
        return [strip(v) for v in obj]
    return obj


def main():
    first, again = load(PKG), load(ROOT)
    rerun_checks, _ = check(again)
    a, b = recompute(first), recompute(again)
    with open(os.path.join(ROOT, "driver.json")) as f:
        driver = json.load(f)
    differences, per_run, exact_runs = [], [], 0
    for name in EXPECTED:
        e1, e2 = a["per_run_endpoint"][name], b["per_run_endpoint"][name]
        same = strip(first["runs"][name]["progress"]) == strip(again["runs"][name]["progress"]) and \
            strip(first["runs"][name]["summary"]) == strip(again["runs"][name]["summary"])
        exact_runs += same
        per_run.append({"run": name, "endpoint_first": e1, "endpoint_rerun": e2, "abs_diff": abs(e2 - e1),
                        "checkpoints_and_summary_identical": same,
                        "seconds_first": first["runs"][name]["receipt"]["seconds"],
                        "seconds_rerun": again["runs"][name]["receipt"]["seconds"]})
        if abs(e2 - e1) > ENDPOINT_TOL:
            differences.append(f"{name}: endpoint {e1} against {e2}")
    if a["verdict"] != b["verdict"]:
        differences.append(f"recomputed verdict {a['verdict']} against {b['verdict']}")
    if first["analysis"].get("verdict") != again["analysis"].get("verdict"):
        differences.append(f"sealed analysis verdict {first['analysis'].get('verdict')} against {again['analysis'].get('verdict')}")
    differences += [f"rerun check failed: {c['name']}" for c in rerun_checks if not c["ok"]]
    if driver.get("copy_seal_changed") or driver.get("analysis_returncode") != 0:
        differences.append(f"driver: seal changes {driver.get('copy_seal_changed')}, analysis exit {driver.get('analysis_returncode')}")
    seal_same = sha256(os.path.join(PKG, "results", "freeze.json")) == sha256(os.path.join(ROOT, "results", "freeze.json"))
    if not seal_same:
        differences.append("the copied seal differs from the package seal")
    analysis_same = first["analysis"] == again["analysis"]
    record = {
        "label": "clean rerun",
        "environment": "the locked environment/.venv linked into the copy, not rebuilt (Python 3.11.15, stable-baselines3 2.9.2, "
                       "torch 2.15.0, gymnasium 1.4.0, numpy 2.4.6); bytecode off in the driver and in every run: "
                       "PYTHONDONTWRITEBYTECODE=1 and PYTHONPYCACHEPREFIX set to a path that never exists, so no .pyc was "
                       "read or written; the sealed runner's own child environment otherwise unchanged",
        "root": "results/rerun-clean (byte-identical copy of the 8 sealed files and results/freeze.json)",
        "started": driver.get("started"), "finished": driver.get("finished"),
        "commands": COMMANDS,
        "compared": ["results/extension/<run>/progress.jsonl: success and reward0_fraction at each of 10 checkpoints",
                     "results/extension/<run>/summary.json: every field except wall_seconds",
                     "per-run endpoint (mean success over 10 checkpoints), 14 runs",
                     "results/extension-analysis.json: every field, including verdict",
                     "validator verdict recomputed from both directories"],
        "excluded_fields": ["wall_s", "wall_seconds", "receipt and index seconds", "receipt cmd, cwd and input paths (root differs)"],
        "tolerances": {"per_run_endpoint_abs": ENDPOINT_TOL, "verdict": "unchanged"},
        "matched": not differences,
        "differences": differences,
        "rerun_checks_passed": f"{sum(c['ok'] for c in rerun_checks)} of {len(rerun_checks)}",
        "exact": {"runs_identical": f"{exact_runs} of {len(EXPECTED)}", "analysis_identical": analysis_same,
                  "max_endpoint_abs_diff": max(r["abs_diff"] for r in per_run)},
        "verdict": {"first": a["verdict"], "rerun": b["verdict"], "sealed_analysis_rerun": again["analysis"].get("verdict")},
        "primary_endpoint": {"first": a["primary_endpoint"], "rerun": b["primary_endpoint"]},
        "per_run": per_run,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: record[k] for k in ("matched", "differences", "rerun_checks_passed", "exact", "verdict")}))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
