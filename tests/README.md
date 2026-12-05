# tests

`test_study.py`: 10 unit tests from 6 test functions: the goal is resampled each episode, reward 0 comes only on reaching the goal, a run refuses to overwrite, the exact sign-flip p, the decision rules (parametrized) and the extension preflight.

```
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

Run from the package folder after `uv sync` in `environment/`.
