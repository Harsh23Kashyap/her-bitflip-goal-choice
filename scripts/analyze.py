"""Primary analysis of the sealed extension: paired difference in mean checkpoint success, future minus final."""
import itertools
import json
import math
import os
import sys

MARGIN = 0.10
DISCORDANT_MIN_DIFF = 0.02
DISCORDANT_FLOOR = 5
ALPHA = 0.05
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179}


def checkpoint_mean(progress_path, key):
    with open(progress_path) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    return sum(r[key] for r in rows) / len(rows)


def sign_flip_p(diffs):
    observed = abs(sum(diffs))
    hits = total = 0
    for signs in itertools.product((1, -1), repeat=len(diffs)):
        total += 1
        hits += abs(sum(s * d for s, d in zip(signs, diffs))) >= observed - 1e-12
    return hits / total


def decide(pairs):
    """pairs: list of dicts with auc_final, auc_future, r0_final, r0_future (one per seed)."""
    d = [p["auc_future"] - p["auc_final"] for p in pairs]
    m = len(d)
    mean = sum(d) / m
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (m - 1)) if m > 1 else float("nan")
    half = T975[m - 1] * sd / math.sqrt(m) if m > 1 else float("nan")
    p = sign_flip_p(d)
    discordant = sum(abs(x) >= DISCORDANT_MIN_DIFF for x in d)
    mechanism = all(q["r0_future"] > q["r0_final"] for q in pairs)
    if discordant < DISCORDANT_FLOOR and not (-MARGIN < mean - half and mean + half < MARGIN):
        verdict = "inconclusive (too few discordant pairs)"
    elif p < ALPHA and mean > 0:
        verdict = "supported" if mechanism else "mechanism not supported"
    elif p < ALPHA and mean < 0:
        verdict = "reversed"
    elif -MARGIN < mean - half and mean + half < MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    return {"pairs": m, "mean_diff": mean, "sd_diff": sd, "ci95": [mean - half, mean + half], "sign_flip_p": p,
            "discordant_pairs": discordant, "mechanism_check_all_seeds": mechanism, "verdict": verdict}


def load_pairs(ext_dir, seeds, n_bits=16, k=1):
    pairs = []
    for s in seeds:
        row = {}
        for arm in ("final", "future"):
            prog = os.path.join(ext_dir, f"n{n_bits}-{arm}-k{k}-s{s}", "progress.jsonl")
            row[f"auc_{arm}"] = checkpoint_mean(prog, "success")
            row[f"r0_{arm}"] = checkpoint_mean(prog, "reward0_fraction")
        pairs.append({"seed": s, **row})
    return pairs


def main():
    pkg = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.join(pkg, "scripts"))
    from run_extension import SEEDS
    sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(pkg, "..", "..", "toolkit")))
    from prt.integrity import open_new
    pairs = load_pairs(os.path.join(pkg, "results", "extension"), SEEDS)
    result = {"pairs_detail": pairs, **decide(pairs)}
    with open_new(os.path.join(pkg, "results", "extension-analysis.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: v for k, v in result.items() if k != "pairs_detail"}))


if __name__ == "__main__":
    main()
