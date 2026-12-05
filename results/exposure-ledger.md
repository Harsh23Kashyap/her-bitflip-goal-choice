# Exposure ledger

Every run that touched this task before the seal. The evaluation cohort (seeds 101 to 107, both extension arms) has not been run.

| Date | What ran | Seeds | n | Arms | Steps | Purpose | Outputs |
|---|---|---|---|---|---|---|---|
| 2026-12-01 | `src/her_bitflip.py` smoke | 1 | 16 | final k = 1 | 4,000 | throughput | `results/smoke/n16-final-k1-s1-4000steps/` |
| 2026-12-01 | `scripts/run_baseline.py` | 9001 | 16 | none | 50,000 | baseline ordering | `results/baseline-dev/` |
| 2026-12-01 | `scripts/run_baseline.py` | 9001, 9002 | 16 | final k = 1 | 50,000 | baseline ordering and spread for the power check | `results/baseline-dev/` |
| 2026-12-01 | `tests/test_study.py` | 0 | 4 | final k = 1 | 200 | write-once test (temporary directory, deleted by pytest) | none kept |

- The future strategy has not been run on any seed at any n.
- Seed 1 was exposed by the smoke run, so it is not in the evaluation cohort; neither are 9001 and 9002.
- After the seal (2026-12-01 23:55 to 2026-12-02 00:02): the evaluation cohort ran once, 14 of 14 runs, into `results/extension/` (record in `results/extension-run.json`); its 7 future runs are the first runs of that strategy. The rows above stay the full pre-seal exposure.
- Clean rerun after the seal (2026-12-02 00:09 to 00:19): the same 14 cohort runs again, from a byte-identical copy of the sealed files, into `results/rerun-clean/` (record in `results/rerun.json`). No new seed and no new arm was exposed.
