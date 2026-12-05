"""Pre-seal discriminating-power check on the development slice (seeds 9001 and 9002)."""
import json
import math
import os

from common import PKG
from prt.integrity import open_new

DEV = os.path.join(PKG, "results", "baseline-dev")
T975 = {4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201}
T80 = {4: 0.941, 5: 0.920, 6: 0.906, 7: 0.896, 8: 0.889, 9: 0.883, 10: 0.879, 11: 0.876}
SD_FLOOR = 0.05  # two seeds cannot estimate a spread; never assume less than this
MARGIN = 0.10


def summary(name):
    with open(os.path.join(DEV, name, "summary.json")) as f:
        return json.load(f)


def main():
    none, her = summary("n16-none-k1-s9001"), [summary(f"n16-final-k1-s{s}") for s in (9001, 9002)]
    ordering = none["final_success"] <= 0.10 and all(
        h["final_success"] >= 0.50 and h["final_success"] - none["final_success"] >= 0.40 for h in her)
    aucs = [h["auc"] for h in her]
    sd_obs = abs(aucs[0] - aucs[1]) / math.sqrt(2)
    sd_auc = max(sd_obs, SD_FLOOR)
    sd_diff = math.sqrt(2) * sd_auc
    mde = {m: (T975[m - 1] + T80[m - 1]) * sd_diff / math.sqrt(m) for m in range(5, 13)}
    smallest = min(m for m, v in mde.items() if v <= MARGIN)
    out = {
        "ordering_shown": ordering,
        "none_final_success": none["final_success"],
        "her_final_success": [h["final_success"] for h in her],
        "her_auc": aucs, "sd_auc_observed": sd_obs, "sd_auc_used": sd_auc, "sd_diff_assumed": sd_diff,
        "mde_paired_t_alpha05_power80": {str(m): round(v, 4) for m, v in mde.items()},
        "margin": MARGIN, "smallest_cohort_with_mde_at_most_margin": smallest,
        "her_auc_headroom": [1 - a for a in aucs],
    }
    with open_new(os.path.join(PKG, "results", "dev", "discriminating-power.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
