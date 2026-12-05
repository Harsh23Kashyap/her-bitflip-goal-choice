# Third-party notices

## Used to produce the results

- Stable-Baselines3 2.9.2, MIT license, https://github.com/DLR-RM/stable-baselines3 (commit 0cdcd200deef06b9ad0af72f6ddfb07c06c6df39). DQN, HerReplayBuffer and BitFlippingEnv, installed from the PyPI wheel. No source file is copied into this package; `src/her_bitflip.py` subclasses the installed environment.
- Gymnasium 1.4.0, MIT license, https://github.com/Farama-Foundation/Gymnasium. Environment API used by Stable-Baselines3.
- The full dependency pin list is `environment/uv.lock`.

## Used to build the website

- Vite 7.3.8 (MIT), Rollup 4.69.2 (MIT), esbuild 0.28.2 (MIT) and TypeScript 5.9.3 (Apache-2.0), as build tools from `website/package.json`. The built site in `website/dist/` holds only this package's own code, styles and data.
- Fonts are system font stacks (Avenir Next, Charter, Menlo and their fallbacks); no font file is bundled.

## Design review method

- Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), commit 620163e. Its `signs.md` checklist and its direction method were used to review the website; the findings are in `website/UNSLOP_REVIEW.md`. No Unslop text, code or image is included in the site.

## Paper

- Andrychowicz et al., Hindsight Experience Replay, NIPS 2017, arXiv 1707.01495v3 (https://arxiv.org/abs/1707.01495v3), distributed under the arXiv non-exclusive distribution license. The site restates its bit-flipping result from Section 3.1 and Figure 1 in plain words and links the abstract page; no figure or text block is reproduced.
