# Sources

All fetched on 2026-12-01.

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Hindsight Experience Replay, PDF | https://arxiv.org/pdf/1707.01495v3 | arXiv v3, 23 Feb 2018; sha256 89db330bb254d9c8818c61f2749cbe8f0535e8b487333409c5dc8cd8b3c89a04 | arXiv non-exclusive distribution license 1.0 (link on the abstract page) | Chosen paper: method, bit-flipping result (Section 3.1, Figure 1), Appendix A settings |
| Hindsight Experience Replay, arXiv source bundle | https://arxiv.org/e-print/1707.01495v3 | v3 | same as the PDF | Checked for LaTeX source; it holds only the compiled PDF and a stub `main.tex` |
| arXiv API metadata | http://export.arxiv.org/api/query (id_list including 1707.01495 and 1506.02438) | queried 2026-12-01 | arXiv API terms | Author lists, versions, dates |
| Generalized Advantage Estimation, PDF | https://arxiv.org/pdf/1506.02438v6 | arXiv v6, 20 Oct 2018; sha256 5aa736ccf3517a1f36d0ca8146982e69beaf9a2bdccac2ae324f780743bc045e | arXiv non-exclusive distribution license 1.0 (link on the abstract page) | Candidate 2: authorship, affiliation, cart-pole experiment |
| Stable-Baselines3 | https://github.com/DLR-RM/stable-baselines3 | tag v2.9.2, commit 0cdcd200deef06b9ad0af72f6ddfb07c06c6df39 (shallow clone in the shared cache) | MIT (LICENSE read) | `BitFlippingEnv`, `HerReplayBuffer`, goal strategies; DQN for the reproduction |
| Stable-Baselines3 on PyPI | https://pypi.org/pypi/stable-baselines3/json | 2.9.2 (latest on 2026-12-01), requires Python 3.10 or newer | MIT | Release pin |
| Gymnasium | https://raw.githubusercontent.com/Farama-Foundation/Gymnasium/v1.4.0/LICENSE | 1.4.0 | MIT (LICENSE read) | Environment API used by SB3 |
| sb3-contrib | https://raw.githubusercontent.com/Stable-Baselines-Team/stable-baselines3-contrib/HEAD/LICENSE | default branch (HEAD) on 2026-12-01 | MIT (LICENSE read) | Candidate 2 route (TRPO with GAE); not used |
| UC Berkeley EECS faculty page | https://www2.eecs.berkeley.edu/Faculty/Homepages/abbeel.html | page as of 2026-12-01 | public web page | Title, department, institutional email |
| Personal homepage | https://people.eecs.berkeley.edu/~pabbeel/ | page as of 2026-12-01 | public web page | Current positions and affiliation history |
