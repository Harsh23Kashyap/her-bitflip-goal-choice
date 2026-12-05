# scripts

- `run_baseline.py`: the development-seed reproduction (seeds 9001 and 9002), outputs in `results/baseline-dev/`.
- `power_check.py`: discriminating power from the development runs, into `results/dev/discriminating-power.json`.
- `run_extension.py`: the sealed cohort runs (future and final, k = 1, seeds 101 to 107), outputs in `results/extension/`. It checks the seal first and refuses to write over existing outputs.
- `analyze.py`: the sealed analysis, into `results/extension-analysis.json`.
- `common.py`: shared run arguments and the clean child environment (no credentials reach the runs).
- `rerun_clean.py`: the clean rerun; copies the sealed files into `results/rerun-clean/` and runs the sealed runner and analysis there unchanged. It refuses to run if that folder exists.

Run them with the locked environment, for example `environment/.venv/bin/python scripts/analyze.py` from the package folder. The runners need `PRT_TOOLKIT` (the toolkit that holds `prt.integrity`); see `environment/README.md`.
