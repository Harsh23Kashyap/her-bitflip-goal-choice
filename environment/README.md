# Environment

Python 3.11 with packages pinned in `uv.lock` (resolved from `pyproject.toml`). CPU only, no GPU, no dataset download.

Fresh machine:

```
cd environment
uv sync --python python3.11 --frozen
cd ..
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

- `--frozen` installs exactly the locked versions and fails rather than re-resolving.
- The scripts import `prt.integrity` from the toolkit at `../../toolkit` relative to the package. Set `PRT_TOOLKIT` to its path if the package sits elsewhere.
- The runners start training processes with only `PATH`, `HOME`, `PRT_TOOLKIT`, `PYTHONHASHSEED=0` and one torch thread, so no credentials reach them.
