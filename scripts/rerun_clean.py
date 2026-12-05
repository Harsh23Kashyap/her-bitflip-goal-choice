"""Clean rerun: the sealed runner and analysis, unchanged, on a byte-identical copy of the sealed files.

The copy lives in results/rerun-clean/ because the sealed runner writes to <root>/results/extension/ and
refuses to overwrite it. The locked venv is linked, not rebuilt. Bytecode is off in this process and in
every child: nothing is written, and the cache prefix points at a path that never exists, so no stored
.pyc file is read either.
"""
import json
import os
import shutil
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
ROOT = os.path.join(PKG, "results", "rerun-clean")
NO_PYC = os.path.join(ROOT, "no-pycache")
BYTECODE_OFF = {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": NO_PYC}

sys.dont_write_bytecode = True
sys.pycache_prefix = NO_PYC


def stage_root():
    if os.path.exists(ROOT):
        sys.exit(f"refusing to overwrite {ROOT}")
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        sealed = list(json.load(f)["files"])
    for rel in sealed + ["results/freeze.json"]:
        dst = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(PKG, rel), dst)
    os.symlink(os.path.join(PKG, "environment", ".venv"), os.path.join(ROOT, "environment", ".venv"))
    return sealed


def main():
    os.environ["PRT_TOOLKIT"] = TOOLKIT
    sys.path.insert(0, TOOLKIT)
    from prt.integrity import check_seal, open_new
    changed = check_seal(PKG)
    if changed:
        sys.exit("; ".join(changed))
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    sealed = stage_root()
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import run_extension
    sealed_env = run_extension.clean_env
    run_extension.clean_env = lambda: {**sealed_env(), **BYTECODE_OFF}
    run_extension.main(ROOT)
    analysis = subprocess.run([os.path.join(ROOT, "environment", ".venv", "bin", "python"), "-B",
                               os.path.join(ROOT, "scripts", "analyze.py")],
                              env={**sealed_env(), **BYTECODE_OFF}, capture_output=True, text=True)
    with open_new(os.path.join(ROOT, "driver.json")) as f:
        json.dump({"started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                   "copied_sealed_files": sealed, "child_env_added": BYTECODE_OFF,
                   "copy_seal_changed": check_seal(ROOT), "analysis_returncode": analysis.returncode,
                   "analysis_stdout": analysis.stdout, "analysis_stderr": analysis.stderr}, f, indent=1)
    print(analysis.stdout, analysis.stderr)
    return analysis.returncode


if __name__ == "__main__":
    sys.exit(main())
