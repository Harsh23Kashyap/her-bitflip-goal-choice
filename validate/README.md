# validate

- `validate_extension.py`: a separately written validator (standard library only, imports no study code). It recomputes every run's endpoint and reward-0 mean, the paired differences, the interval, the sign-flip p and the verdict from the stored logs, and checks that 15 planted corruptions are rejected. `python3 -B validate/validate_extension.py --dry-run` prints the result without writing; without the flag it writes `results/extension-validation.json` and refuses to replace an existing one.
- `compare_rerun.py`: compares the clean rerun in `results/rerun-clean/` with the first run and writes `results/rerun.json`.
