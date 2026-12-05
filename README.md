# Goal choice in Hindsight Experience Replay on bit-flipping

An independent study of "Hindsight Experience Replay" (Andrychowicz et al., NIPS 2017, arXiv 1707.01495v3, https://arxiv.org/abs/1707.01495v3); not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

## What this is

A small CPU study of the paper's bit-flipping task (Section 3.1, Figure 1). It reproduces the paper's DQN with and without HER contrast on development seeds, then asks one new question about how hindsight goals are chosen, and ships the runs, a separately written validator, a clean rerun and a static website that shows every seed.

## Question

At n = 16 bits and the same relabel ratio (k = 1), does relabeling with a later state of the same episode (future) make DQN with HER learn faster than relabeling with the episode's last state (final)?

## Finding

- Supported (actual local execution, 7 seed pairs, seeds 101 to 107). Future minus final, in each run's mean greedy success over 10 checkpoints: +0.137 on average, and all 7 paired differences are positive (+0.092 to +0.214).
- Control: final with k = 1 scored 0.506 to 0.604 per run over 7 runs; future scored 0.648 to 0.738 over 7 runs.
- 95% paired t-interval +0.09998 to +0.175. Its lower end is 0.00002 under the +0.10 target, so these 7 pairs do not rule out an effect just below +0.10. Exact sign-flip p = 2/128 = 0.016.
- Mechanism check, 7 of 7 seeds: the reward-0 share of a 1,024-transition replay sample was 0.157 to 0.163 under future and 0.066 to 0.077 under final.

Full write-up: `FINDINGS.md`. Every number with its source: `CLAIMS.md` and `claims.json`.

## Reproduced, extended, built

- Reproduced: at n = 16 and 50,000 steps on development seeds outside the cohort, DQN without HER stayed at 0.00 success (seed 9001) and DQN with HER (final, k = 1) ended at 1.00 and 0.96 (seeds 9001 and 9002). The paper reports that DQN without HER solves the task only for n ≤ 13 and DQN with HER for n up to 50. Details: `BASELINE_FIDELITY.md`.
- Extended and measured: future against final at k = 1, 7 seed pairs, sealed in `PROTOCOL.md` (`results/freeze.json`) before the runs.
- Built: a static website (`website/`). It shows the paper's result beside ours and the paired differences, and has a seed bench: pick a seed, compare two seeds, step through the 10 checkpoints, and export a seed record that `website/tools/check_export.py` checks against the stored logs.

## How to run

All commands run from this folder. Python 3.11 and uv for the study, Node.js and npm for the site.

```
cd environment && uv sync --python python3.11 --frozen && cd ..
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
python3 -B validate/validate_extension.py --dry-run
python3 -B website/tools/check_export.py qa/exports/seed-103-record.json
cd website && npm ci && npm run build && npm run check && npm run preview
```

- The tests are 10 unit tests. The validator uses the standard library only; `--dry-run` prints its checks without writing `results/extension-validation.json`. The preview server binds 127.0.0.1.
- `scripts/run_extension.py` (the cohort runs) and `scripts/rerun_clean.py` (the clean rerun into `results/rerun-clean/`) refuse to write over existing outputs. Both check the seal with `prt.integrity` from a toolkit folder named by `PRT_TOOLKIT`; that toolkit is not part of this folder. Across the first run and the rerun, each run took 26.8 to 57.1 s on one CPU thread.

## Evidence labels

`actual local execution` (runs on one laptop), `separately implemented local validation` (the validator), `clean rerun` (14 of 14 runs identical), `locally frozen` (the sealed protocol), `authored diagnostic` (a print-only read with no stored script), `locally QA checked` (the website), `unrun` (not done).

## Limits

- The gain is in learning speed. At 50,000 steps success was 0.94 to 1.00 under final and 0.98 to 1.00 under future (authored diagnostic).
- One DQN configuration in Stable-Baselines3 2.9.2, n = 16, k = 1, 50,000 steps per run. If bit-flipping used the paper's full DDPG schedule, this budget is about 1/50 of it.
- Stable-Baselines3's future strategy can draw the transition's own next state as the goal; an implementation that leaves it out may show a smaller gap (untested).
- Not a check of the paper's Figure 6, where the strategies are compared on manipulation tasks and k changes with the strategy.
- 7 seeds. Later work was not searched, so this comparison may already be published.

## Licenses and credits

- This study's code, results and site: MIT (`LICENSE`).
- Stable-Baselines3 and Gymnasium (MIT), the build tools, the paper and the design review method: `THIRD_PARTY_NOTICES.md`. Data and dependency licenses: `DATA_AND_LICENSES.md`.
