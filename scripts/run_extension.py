"""Sealed extension: future against final (both k = 1) at n = 16 on evaluation seeds 101 to 107."""
import json
import os
import sys

from common import LOCK, PKG, SRC, clean_env, run_args
from prt.integrity import append_progress, check_seal, open_new, run_with_receipt

N_BITS, STEPS, EVAL_EVERY, EVAL_EPISODES = 16, 50_000, 5_000, 50
SEEDS = list(range(101, 108))
ARMS = [("final", 1), ("future", 1)]


def preflight(pkg, out):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal at results/freeze.json"]
    changed = check_seal(pkg)
    if changed:
        return [f"sealed file {c}" for c in changed]
    if os.path.exists(out):
        return [f"refusing to overwrite {out}"]
    return []


def main(pkg=PKG):
    out = os.path.join(pkg, "results", "extension")
    problems = preflight(pkg, out)
    if problems:
        sys.exit("; ".join(problems))
    os.makedirs(os.path.join(out, "receipts"))
    outputs, failures = [], 0
    for seed in SEEDS:
        for strategy, k in ARMS:
            name = f"n{N_BITS}-{strategy}-k{k}-s{seed}"
            cmd = run_args(N_BITS, strategy, k, seed, STEPS, EVAL_EVERY, EVAL_EPISODES, os.path.join(out, name))
            rec = run_with_receipt(cmd, os.path.join(out, "receipts", f"{name}.json.gz"), cwd=pkg, timeout=1800,
                                   env=clean_env(), inputs=(SRC, LOCK))
            failures += rec["returncode"] != 0
            append_progress(os.path.join(out, "progress.jsonl"),
                            {"run": name, "returncode": rec["returncode"], "timed_out": rec["timed_out"], "seconds": rec["seconds"]})
            outputs.append(os.path.relpath(os.path.join(out, "receipts", f"{name}.json.gz"), pkg))
            if rec["returncode"] == 0:
                outputs.append(os.path.relpath(os.path.join(out, name, "summary.json"), pkg))
    with open_new(os.path.join(pkg, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 1 if failures else 0, "failure_kept": bool(failures),
                   "failed_runs": failures, "outputs": outputs}, f, indent=1)


if __name__ == "__main__":
    main()
