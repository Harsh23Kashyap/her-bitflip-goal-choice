# Feasibility

Checked 2026-12-01 on an Apple M4 Pro laptop (14 cores, 48 GB), CPU only, while other jobs held the machine at a load average near 300.

## Tool versions (installed and imported)

- Python 3.11.15 (Homebrew), uv 0.11.31.
- stable-baselines3 2.9.2, gymnasium 1.4.0, torch 2.15.0, numpy 2.4.6, pytest 9.2.0. The lock resolves 41 packages.
- Lockfile: `environment/uv.lock`, sha256 78b3ff3f53ab3e244e456ea99eb54abbda89ef0c178fd8b29635c97bf546a82a. Project file: `environment/pyproject.toml`, sha256 d0c74fb78aba0b544338ed31ba5bbd08dbf080c126501b180c219c07991d188f.

## Install commands run

```
cd environment
export UV_CACHE_DIR=<workspace>/cache/uv
uv lock --python /opt/homebrew/opt/python@3.11/bin/python3.11
uv sync --python /opt/homebrew/opt/python@3.11/bin/python3.11 --frozen
```

All wheels came from PyPI through the shared uv cache (no build step, no install scripts). The environment is 703 MB in `environment/.venv`, which manifests and archives leave out.

## Pinned inputs

- Paper: arXiv 1707.01495v3 PDF, sha256 89db330bb254d9c8818c61f2749cbe8f0535e8b487333409c5dc8cd8b3c89a04.
- Code read: Stable-Baselines3 tag v2.9.2, commit 0cdcd200deef06b9ad0af72f6ddfb07c06c6df39 (MIT). The installed wheel is the same release.
- Data: none. The environment generates every start state and goal from the run seed.
- Our training module: `src/her_bitflip.py`, sha256 9990c0afa70005619a38aa8773aa19ea473af86fa4ae9dcc0da9752246c6f41f at the time of the baseline.

## Preflight results

- Smoke run (actual local execution): n = 16, HER final k = 1, seed 1, 4,000 steps. Training with 4 evaluations of 50 episodes took 8.3 s, about 480 steps per second; the whole process took 19.3 s including imports. The `prt heavy` queue held it for about 9 minutes first.
- Baseline slice (actual local execution): 3 runs of 50,000 steps took 26.6 s, 28.1 s and 30.2 s each, with one torch thread.
- Tests: `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests` passed 10 of 10 in 4.5 s.
- Extension cost estimate: 14 runs of 50,000 steps. At 27 to 30 s per final run that is about 7 minutes; the future arm has not run, so its cost is unmeasured.
