"""Development-slice baseline: DQN with and without HER (final, k = 1) at n = 16. Runs before the seal."""
import os
import sys

from common import LOCK, PKG, SRC, clean_env, run_args
from prt.integrity import append_progress, run_with_receipt

N_BITS, STEPS, EVAL_EVERY, EVAL_EPISODES = 16, 50_000, 5_000, 50
RUNS = [("none", 1, 9001), ("final", 1, 9001), ("final", 1, 9002)]
OUT = os.path.join(PKG, "results", "baseline-dev")


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    os.makedirs(os.path.join(OUT, "receipts"))
    for strategy, k, seed in RUNS:
        name = f"n{N_BITS}-{strategy}-k{k}-s{seed}"
        cmd = run_args(N_BITS, strategy, k, seed, STEPS, EVAL_EVERY, EVAL_EPISODES, os.path.join(OUT, name))
        rec = run_with_receipt(cmd, os.path.join(OUT, "receipts", f"{name}.json.gz"), cwd=PKG, timeout=1800,
                               env=clean_env(), inputs=(SRC, LOCK))
        append_progress(os.path.join(OUT, "progress.jsonl"),
                        {"run": name, "returncode": rec["returncode"], "timed_out": rec["timed_out"], "seconds": rec["seconds"]})
        print(name, rec["returncode"], rec["seconds"], flush=True)


if __name__ == "__main__":
    main()
