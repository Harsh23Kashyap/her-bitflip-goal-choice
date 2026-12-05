"""Separately written validator for the sealed extension (future against final, k = 1, n = 16).

Inputs are the raw run outputs, the seal and the analysis record. Every rule below is taken from
PROTOCOL.md (cohort, arms, budget, endpoint, test, interval, verdict order); no producer module is imported.
"""
import argparse
import copy
import gzip
import hashlib
import itertools
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SEEDS = tuple(range(101, 108))
DEV_SEEDS = (9001, 9002, 1)
ARMS = ("final", "future")
N_BITS, K, STEPS, EVAL_EVERY, EPISODES, R0_SAMPLE = 16, 1, 50_000, 5_000, 50, 1024
CHECKPOINTS = tuple(range(EVAL_EVERY, STEPS + 1, EVAL_EVERY))
T_DF6 = 2.447
MARGIN, DISCORDANT_DIFF, DISCORDANT_FLOOR, ALPHA = 0.10, 0.02, 5, 0.05
TOL = 1e-9
LOCK_NAMES = {"stable_baselines3": "stable-baselines3", "torch": "torch", "gymnasium": "gymnasium", "numpy": "numpy"}

# Stated in the stage 9 notes; rounded as written there.
REPORTED = {"positive_pairs": 7, "d_range": (0.092, 0.214), "final_range": (0.506, 0.604),
            "future_range": (0.648, 0.738), "r0_final_range": (0.066, 0.077), "r0_future_range": (0.157, 0.163),
            "receipt_seconds_range": (26.8, 34.1), "outputs_listed": 46}


def run_name(arm, seed):
    return f"n{N_BITS}-{arm}-k{K}-s{seed}"


EXPECTED = [run_name(arm, s) for s in SEEDS for arm in ARMS]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def load(root):
    ext = os.path.join(root, "results", "extension")
    inputs = {}

    def track(path):
        inputs[os.path.relpath(path, PKG)] = sha256(path)
        return path

    dirs = sorted(d for d in os.listdir(ext) if os.path.isdir(os.path.join(ext, d)) and d != "receipts")
    runs = {}
    for d in dirs:
        prog, summ = os.path.join(ext, d, "progress.jsonl"), os.path.join(ext, d, "summary.json")
        rec = os.path.join(ext, "receipts", f"{d}.json.gz")
        runs[d] = {"progress": read_jsonl(track(prog)) if os.path.exists(prog) else None,
                   "summary": json.load(open(track(summ))) if os.path.exists(summ) else None,
                   "receipt": json.loads(gzip.decompress(open(track(rec), "rb").read())) if os.path.exists(rec) else None}
    seal = json.load(open(track(os.path.join(root, "results", "freeze.json"))))
    with open(track(os.path.join(root, "environment", "uv.lock"))) as f:
        lock = f.read()
    record_path = os.path.join(root, "results", "extension-run.json")
    record = json.load(open(track(record_path)))
    return {"root": root, "dirs": dirs, "runs": runs,
            "receipt_files": sorted(os.listdir(os.path.join(ext, "receipts"))),
            "index": read_jsonl(track(os.path.join(ext, "progress.jsonl"))),
            "analysis": json.load(open(track(os.path.join(root, "results", "extension-analysis.json")))),
            "run_record": record,
            "outputs_exist": {o: os.path.exists(os.path.join(root, o)) for o in record.get("outputs", [])},
            "seal": seal, "current_sha": {rel: sha256(os.path.join(root, rel)) for rel in seal["files"]},
            "lock_versions": {k: _lock_version(lock, v) for k, v in LOCK_NAMES.items()},
            "dev_seeds_seen": _dev_seeds(root), "inputs": inputs}


def _lock_version(lock, name):
    m = re.search(rf'^name = "{re.escape(name)}"\nversion = "([^"]+)"', lock, re.M)
    return m.group(1) if m else None


def _dev_seeds(root):
    seen = set()
    for sub in ("baseline-dev", "smoke"):
        d = os.path.join(root, "results", sub)
        if os.path.isdir(d):
            seen |= {int(m.group(1)) for n in os.listdir(d) if (m := re.search(r"-s(\d+)", n))}
    return sorted(seen)


def is_multiple(x, denom):
    return abs(x * denom - round(x * denom)) < 1e-6


def sign_flip_p(d):
    obs = abs(sum(d))
    hits = sum(abs(sum(s * x for s, x in zip(signs, d))) >= obs - 1e-12
               for signs in itertools.product((1, -1), repeat=len(d)))
    return hits / 2 ** len(d)


def decide(mean, lo, hi, p, discordant, mechanism):
    tie = p >= ALPHA and -MARGIN < lo and hi < MARGIN
    if discordant < DISCORDANT_FLOOR and not tie:
        return "inconclusive"
    if p < ALPHA and mean > 0:
        return "supported" if mechanism else "mechanism not supported"
    if p < ALPHA and mean < 0:
        return "reversed"
    return "tie" if tie else "inconclusive"


def recompute(data):
    endpoint, r0 = {}, {}
    for name in EXPECTED:
        rows = data["runs"].get(name, {}).get("progress") or []
        endpoint[name] = sum(r["success"] for r in rows) / len(rows) if rows else float("nan")
        r0[name] = sum(r["reward0_fraction"] for r in rows) / len(rows) if rows else float("nan")
    d = [endpoint[run_name("future", s)] - endpoint[run_name("final", s)] for s in SEEDS]
    m = len(d)
    mean = sum(d) / m
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (m - 1))
    half = T_DF6 * sd / math.sqrt(m)
    p = sign_flip_p(d)
    discordant = sum(abs(x) >= DISCORDANT_DIFF for x in d)
    mechanism = all(r0[run_name("future", s)] > r0[run_name("final", s)] for s in SEEDS)
    return {"primary_endpoint": mean, "per_seed_d": dict(zip(SEEDS, d)), "per_run_endpoint": endpoint,
            "per_run_reward0_mean": r0, "sd_diff": sd, "ci95": [mean - half, mean + half], "sign_flip_p": p,
            "discordant_pairs": discordant, "positive_pairs": sum(x > 0 for x in d),
            "mechanism_check_all_seeds": mechanism, "meets_target": mean >= MARGIN,
            "verdict": decide(mean, mean - half, mean + half, p, discordant, mechanism)}


def close(a, b):
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= TOL


def check(data, reported=None):
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    bad_seal = [r for r, h in data["seal"]["files"].items() if data["current_sha"].get(r) != h]
    add("seal: every sealed file matches its sha256", not bad_seal, f"{len(data['seal']['files']) - len(bad_seal)} of {len(data['seal']['files'])} match")
    add("membership: run directories are exactly the 14 cohort runs", data["dirs"] == sorted(EXPECTED),
        f"{len(data['dirs'])} directories")
    add("membership: one receipt per cohort run", data["receipt_files"] == sorted(f"{n}.json.gz" for n in EXPECTED),
        f"{len(data['receipt_files'])} receipts")
    idx = data["index"]
    add("order: run index lists the 14 runs in seed-then-arm order", [r.get("run") for r in idx] == EXPECTED,
        f"{len(idx)} index rows")
    add("index: every run returned 0 and none timed out",
        all(r.get("returncode") == 0 and r.get("timed_out") is False for r in idx), "")
    seeds_used = {s.get("seed") for s in (r["summary"] or {} for r in data["runs"].values())}
    add("split: no development seed in the cohort, development slice holds only development seeds",
        not (seeds_used & set(DEV_SEEDS)) and set(data["dev_seeds_seen"]) <= set(DEV_SEEDS),
        f"dev seeds seen outside the cohort: {data['dev_seeds_seen']}")
    sealed_src = data["seal"]["files"].get("src/her_bitflip.py")
    sealed_lock = data["seal"]["files"].get("environment/uv.lock")
    by_index = {r.get("run"): r for r in idx}
    for name in EXPECTED:
        arm, seed = name.split("-")[1], int(name.rsplit("-s", 1)[1])
        run = data["runs"].get(name) or {}
        rows, summ, rec = run.get("progress") or [], run.get("summary") or {}, run.get("receipt") or {}
        steps = tuple(r.get("step") for r in rows)
        add(f"{name}: 10 checkpoints at 5,000-step spacing, in order", steps == CHECKPOINTS, f"{len(rows)} rows")
        add(f"{name}: success values are counts out of 50 episodes, reward-0 fractions out of 1,024",
            all(0 <= r["success"] <= 1 and is_multiple(r["success"], EPISODES) and 0 <= r["reward0_fraction"] <= 1
                and is_multiple(r["reward0_fraction"], R0_SAMPLE) for r in rows) and bool(rows), "")
        ident = {"n_bits": N_BITS, "strategy": arm, "k": K, "seed": seed, "steps": STEPS,
                 "eval_every": EVAL_EVERY, "eval_episodes": EPISODES}
        add(f"{name}: summary identity matches its directory", all(summ.get(k) == v for k, v in ident.items()),
            json.dumps({k: summ.get(k) for k in ident}))
        mean_s = sum(r["success"] for r in rows) / len(rows) if rows else None
        add(f"{name}: summary auc, final success and final reward-0 match progress.jsonl",
            bool(rows) and close(summ.get("auc"), mean_s) and close(summ.get("final_success"), rows[-1]["success"])
            and close(summ.get("reward0_fraction_final"), rows[-1]["reward0_fraction"]),
            f"auc {summ.get('auc')} against recomputed {mean_s}")
        add(f"{name}: summary versions match environment/uv.lock",
            summ.get("versions") == data["lock_versions"], json.dumps(summ.get("versions")))
        cmd = rec.get("cmd") or []
        flags = dict(zip(cmd[2::2], cmd[3::2])) if len(cmd) > 2 else {}
        want = {"--n-bits": str(N_BITS), "--strategy": arm, "--k": str(K), "--seed": str(seed),
                "--steps": str(STEPS), "--eval-every": str(EVAL_EVERY), "--eval-episodes": str(EPISODES)}
        out_ok = flags.get("--out", "").endswith(os.path.join("results", "extension", name))
        add(f"{name}: receipt command carries the protocol arguments", all(flags.get(k) == v for k, v in want.items()) and out_ok,
            " ".join(cmd[2:]))
        shas = rec.get("input_sha256") or {}
        src_sha = [v for p, v in shas.items() if p.endswith("src/her_bitflip.py")]
        lock_sha = [v for p, v in shas.items() if p.endswith("environment/uv.lock")]
        add(f"{name}: receipt input hashes equal the sealed module and lockfile", src_sha == [sealed_src] and lock_sha == [sealed_lock], "")
        try:
            printed = json.loads(rec.get("stdout", "").strip().splitlines()[-1])
        except (ValueError, IndexError):
            printed = None
        add(f"{name}: receipt exit 0, no timeout, printed summary equals summary.json",
            rec.get("returncode") == 0 and rec.get("timed_out") is False and printed == summ, "")
        add(f"{name}: index seconds equal receipt seconds", close((by_index.get(name) or {}).get("seconds"), rec.get("seconds")), "")
    record = data["run_record"]
    must_list = {f"results/extension/receipts/{n}.json.gz" for n in EXPECTED} | {f"results/extension/{n}/summary.json" for n in EXPECTED}
    add("run record: ran, exit 0, 0 failed runs, every listed output exists and covers all receipts and summaries",
        record.get("ran") is True and record.get("exit_code") == 0 and record.get("failed_runs") == 0
        and all(data["outputs_exist"].values()) and must_list <= set(record.get("outputs", [])),
        f"{len(record.get('outputs', []))} outputs listed")
    rc = recompute(data)
    an = data["analysis"]
    detail = an.get("pairs_detail") or []
    add("analysis: per-seed rows in cohort order", [p.get("seed") for p in detail] == list(SEEDS), "")
    add("analysis: per-seed endpoints and reward-0 means equal the recomputed ones",
        len(detail) == len(SEEDS) and all(
            close(p.get(f"auc_{a}"), rc["per_run_endpoint"][run_name(a, p.get("seed"))])
            and close(p.get(f"r0_{a}"), rc["per_run_reward0_mean"][run_name(a, p.get("seed"))])
            for p in detail for a in ARMS if p.get("seed") in SEEDS), "")
    add("analysis: pairs, mean d, SD, interval, sign-flip p, discordant pairs and mechanism flag match",
        an.get("pairs") == len(SEEDS) and close(an.get("mean_diff"), rc["primary_endpoint"])
        and close(an.get("sd_diff"), rc["sd_diff"]) and all(close(a, b) for a, b in zip(an.get("ci95") or [None, None], rc["ci95"]))
        and close(an.get("sign_flip_p"), rc["sign_flip_p"]) and an.get("discordant_pairs") == rc["discordant_pairs"]
        and an.get("mechanism_check_all_seeds") == rc["mechanism_check_all_seeds"],
        f"mean d {rc['primary_endpoint']:.5f}, ci95 {rc['ci95'][0]:.5f} to {rc['ci95'][1]:.5f}, p {rc['sign_flip_p']}")
    add("analysis: verdict follows the protocol's verdict order", str(an.get("verdict", "")).split(" (")[0] == rc["verdict"],
        f"recomputed {rc['verdict']}, reported {an.get('verdict')}")
    if reported:
        add_reported(add, data, rc, reported)
    return out, rc


def add_reported(add, data, rc, rep):
    def rng(values, places):
        return (round(min(values), places), round(max(values), places))

    end = rc["per_run_endpoint"]
    r0 = rc["per_run_reward0_mean"]
    secs = [data["runs"][n]["receipt"]["seconds"] for n in EXPECTED if (data["runs"].get(n) or {}).get("receipt")]
    pairs = [("positive pairs", rc["positive_pairs"], rep["positive_pairs"]),
             ("range of d", rng(rc["per_seed_d"].values(), 3), rep["d_range"]),
             ("final endpoint range", rng([end[run_name("final", s)] for s in SEEDS], 3), rep["final_range"]),
             ("future endpoint range", rng([end[run_name("future", s)] for s in SEEDS], 3), rep["future_range"]),
             ("final reward-0 range", rng([r0[run_name("final", s)] for s in SEEDS], 3), rep["r0_final_range"]),
             ("future reward-0 range", rng([r0[run_name("future", s)] for s in SEEDS], 3), rep["r0_future_range"]),
             ("receipt seconds range", rng(secs, 1) if len(secs) == len(EXPECTED) else None, rep["receipt_seconds_range"]),
             ("outputs listed in the run record", len(data["run_record"].get("outputs", [])), rep["outputs_listed"])]
    for label, got, want in pairs:
        add(f"reported in the stage notes: {label}", got == want, f"recomputed {got}, reported {want}")


def corruptions():
    def swap_checkpoints(d):
        rows = d["runs"][run_name("future", 104)]["progress"]
        rows[3], rows[4] = rows[4], rows[3]

    def edit_success(d):
        d["runs"][run_name("final", 102)]["progress"][5]["success"] += 0.02

    def edit_success_and_summary(d):
        run = d["runs"][run_name("final", 102)]
        run["progress"][5]["success"] += 0.02
        run["summary"]["auc"] = sum(r["success"] for r in run["progress"]) / len(run["progress"])

    def drop_checkpoint(d):
        d["runs"][run_name("future", 101)]["progress"].pop(6)

    def drop_run(d):
        name = run_name("future", 107)
        d["dirs"].remove(name)
        d["runs"].pop(name)

    def add_dev_seed(d):
        src = copy.deepcopy(d["runs"][run_name("final", 101)])
        src["summary"]["seed"] = 9001
        d["runs"][run_name("final", 9001)] = src
        d["dirs"] = sorted(d["dirs"] + [run_name("final", 9001)])

    def swap_arm_dirs(d):
        a, b = run_name("final", 103), run_name("future", 103)
        d["runs"][a], d["runs"][b] = d["runs"][b], d["runs"][a]

    def swap_arm_progress(d):
        a, b = d["runs"][run_name("final", 105)], d["runs"][run_name("future", 105)]
        a["progress"], b["progress"] = b["progress"], a["progress"]

    def flip_summary_label(d):
        d["runs"][run_name("final", 106)]["summary"]["strategy"] = "future"

    def rotate_analysis_rows(d):
        rows = d["analysis"]["pairs_detail"]
        seeds = [r["seed"] for r in rows]
        d["analysis"]["pairs_detail"] = [{**r, "seed": s} for r, s in zip(rows[1:] + rows[:1], seeds)]

    def edit_mean(d):
        d["analysis"]["mean_diff"] += 0.01

    def edit_verdict(d):
        d["analysis"]["verdict"] = "tie"

    def reorder_index(d):
        d["index"][0], d["index"][1] = d["index"][1], d["index"][0]

    def edit_receipt_hash(d):
        shas = d["runs"][run_name("future", 102)]["receipt"]["input_sha256"]
        key = next(p for p in shas if p.endswith("src/her_bitflip.py"))
        shas[key] = "0" * 64

    def edit_sealed_module(d):
        d["current_sha"]["src/her_bitflip.py"] = "f" * 64

    return [("reorder: swap checkpoints 4 and 5 of one run", swap_checkpoints),
            ("score change: one success value +0.02", edit_success),
            ("score change: one success value +0.02 with the summary auc rewritten to match", edit_success_and_summary),
            ("membership: drop one checkpoint", drop_checkpoint),
            ("membership: drop one run", drop_run),
            ("membership: add a development-seed run to the cohort", add_dev_seed),
            ("label flip: exchange the final and future runs of one seed", swap_arm_dirs),
            ("label flip: swap only the progress files of one seed's arms", swap_arm_progress),
            ("label flip: summary strategy edited", flip_summary_label),
            ("reorder: analysis rows shifted against their seeds", rotate_analysis_rows),
            ("score change: reported mean d +0.01", edit_mean),
            ("label flip: reported verdict changed to tie", edit_verdict),
            ("reorder: swap the first two rows of the run index", reorder_index),
            ("hash: receipt input hash of the training module changed", edit_receipt_hash),
            ("hash: sealed training module digest differs from the seal", edit_sealed_module)]


def validate(root, reported=None):
    data = load(root)
    checks, rc = check(data, reported)
    tests = []
    for name, corrupt in corruptions():
        bad = copy.deepcopy(data)
        corrupt(bad)
        failed = [c["name"] for c in check(bad, reported)[0] if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})
    return data, checks, tests, rc


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)
    data, checks, tests, rc = validate(PKG, REPORTED)
    record = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
              "inputs": data["inputs"], "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks_passed": f"{sum(c['ok'] for c in checks)} of {len(checks)}",
              "corruption_tests_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
              "checks": checks, "corruption_tests": tests,
              "recomputed": {**rc, "per_seed_d": {str(k): v for k, v in rc["per_seed_d"].items()}}}
    print(json.dumps({k: record[k] for k in ("passed", "checks_passed", "corruption_tests_rejected")}))
    print(json.dumps({k: rc[k] for k in ("primary_endpoint", "ci95", "sign_flip_p", "discordant_pairs", "verdict")}))
    for c in checks:
        if not c["ok"]:
            print("FAILED:", c["name"], c["detail"])
    for t in tests:
        if not t["rejected"]:
            print("NOT REJECTED:", t["name"])
    if not a.dry_run:
        with open(os.path.join(PKG, "results", "extension-validation.json"), "x") as f:
            json.dump(record, f, indent=1)
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
