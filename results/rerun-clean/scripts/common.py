"""Shared paths and the subprocess environment for the runners."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, TOOLKIT)
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
SRC = os.path.join(PKG, "src", "her_bitflip.py")
LOCK = os.path.join(PKG, "environment", "uv.lock")


def clean_env():
    # No credentials reach the training processes; one torch thread keeps per-run timing comparable on a shared machine.
    return {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp"), "PRT_TOOLKIT": TOOLKIT,
            "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONHASHSEED": "0"}


def run_args(n_bits, strategy, k, seed, steps, eval_every, eval_episodes, out_dir):
    return [PY, SRC, "--n-bits", str(n_bits), "--strategy", strategy, "--k", str(k), "--seed", str(seed),
            "--steps", str(steps), "--eval-every", str(eval_every), "--eval-episodes", str(eval_episodes),
            "--out", out_dir]
