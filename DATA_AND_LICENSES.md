# Data and licenses

## Data

- No dataset was downloaded. The bit-flipping environment generates every state and goal from a seed, so no data license applies.
- Everything under `results/` and `qa/` was produced by this study's own runs and checks. It is covered by the MIT license in `LICENSE`, like the code and the website.

## Paper

- Andrychowicz et al., Hindsight Experience Replay, NIPS 2017, arXiv 1707.01495v3 (https://arxiv.org/abs/1707.01495v3), under the arXiv non-exclusive distribution license. The PDF is not included here; the study restates its bit-flipping result in plain words and links the abstract page.

## Dependencies (from `environment/uv.lock`, license fields read from the installed package metadata)

- stable-baselines3 2.9.2: MIT.
- gymnasium 1.4.0: MIT.
- torch 2.15.0: Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib.
- numpy 2.4.6: BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0.
- Website build tools (Vite, Rollup, esbuild, TypeScript): see `THIRD_PARTY_NOTICES.md`. The built site bundles none of their code.

No dependency requires a license other than MIT for this study's own code.
