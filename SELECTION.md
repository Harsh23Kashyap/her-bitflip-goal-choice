# Paper selection: Pieter Abbeel, UC Berkeley

Checked 2026-12-01. Speed-first shortlist of 2 papers. Candidates were taken in order and the first one to pass the feasibility gate was chosen. Gate: CPU-only Apple laptop, free pip tools, public data, and a primary experiment that fits about 15 minutes per run (30 minutes with its clean rerun) at a scale where the effect still shows.

## Candidate 1: Hindsight Experience Replay (chosen)

- Venue and year: NIPS 2017 (31st Conference on Neural Information Processing Systems, per the paper footer); arXiv 1707.01495v3, 23 Feb 2018.
- Authors: Marcin Andrychowicz, Filip Wolski, Alex Ray, Jonas Schneider, Rachel Fong, Peter Welinder, Bob McGrew, Josh Tobin, Pieter Abbeel, Wojciech Zaremba. Abbeel is author 9 of 10, marked "Equal advising" with Zaremba. The paper prints one affiliation for all authors: OpenAI. His homepage lists "Research Scientist (2016-2017), Advisor (2015- ) OpenAI".
- Open access: https://arxiv.org/abs/1707.01495v3 (PDF sha256 89db330bb254d9c8818c61f2749cbe8f0535e8b487333409c5dc8cd8b3c89a04, 15 pages).
- Result to reproduce: Section 3.1 and Figure 1, the bit-flipping experiment. The paper states "DQN without HER can only solve the task for n ≤ 13 while DQN with HER easily solves the task for n up to 50."
- Code: Stable-Baselines3 v2.9.2 (https://github.com/DLR-RM/stable-baselines3, commit 0cdcd200deef06b9ad0af72f6ddfb07c06c6df39). License MIT; I read the LICENSE file at that commit. It ships `BitFlippingEnv`, `HerReplayBuffer` (strategies future, final, episode) and DQN, installed from a pip wheel. Gymnasium 1.4.0 is MIT; I read its LICENSE at tag v1.4.0. The original OpenAI code was not checked and will not be used.
- Data: none. The environment generates every state and goal, so no dataset or data license applies.
- Feasibility gate:
  - Authorship: pass (co-author and co-advisor, verified on the arXiv PDF).
  - Access: pass (open arXiv PDF).
  - Artifact: pass (MIT pip package with the environment and the HER buffer; no compile step).
  - Data: pass (synthetic).
  - Compute fit: pass, estimated and not yet measured. DQN with a 1-hidden-layer, 256-unit network on 8 to 16 bits is small CPU work. Throughput on this laptop is unmeasured; the feasibility stage times a short smoke run first.
  - Scale: pass. The paper trains on n up to 50 with the DDPG schedule from its Appendix A. Here the plan is a reduced sweep, for example n in {8, 16} with 3 seeds per arm and a capped step budget. n = 16 is past the reported n ≤ 13 limit for DQN without HER, so the collapse should still show if the claim holds at a smaller budget.
  - Known gaps to handle later: the SB3 environment fixes the goal at all ones, while the paper samples a new target each episode, so a small goal-sampling subclass is needed. The paper does not state seeds, the per-n training budget, or the goal strategy used for Figure 1; Section 3.1 describes the final strategy.
- Substance scores (my assessment): scientific value 26/30, centrality 17/25, headroom 14/20, scale invariance 13/15, application and fit 9/10. Total 79/100. Centrality is lower because Figure 1 is the motivating example; the headline results are the MuJoCo manipulation tasks (Figures 3 to 6), which this package does not reproduce.

## Candidate 2: High-Dimensional Continuous Control Using Generalized Advantage Estimation

- Venue and year: ICLR 2016; arXiv 1506.02438v6, 20 Oct 2018.
- Authors: John Schulman, Philipp Moritz, Sergey Levine, Michael I. Jordan, Pieter Abbeel (author 5 of 5). Affiliation on the PDF: Department of Electrical Engineering and Computer Science, University of California, Berkeley.
- Open access: https://arxiv.org/abs/1506.02438v6 (PDF sha256 5aa736ccf3517a1f36d0ca8146982e69beaf9a2bdccac2ae324f780743bc045e, 14 pages).
- CPU-scale result: Section 6.3.1 and Figure 2, cart-pole learning curves as λ varies at γ = 0.99. The caption says "The fastest policy improvement is obtain by intermediate values of λ in the range [0.92, 0.98]."
- Code: no author release was checked in this session. The CPU route would be TRPO with a GAE λ setting from sb3-contrib (MIT; I read its LICENSE on the default branch).
- Data: none (simulated cart-pole, physical parameters from Barto et al. 1983 per Section 6.2.2).
- Feasibility gate: authorship pass, access pass, data pass. Artifact and compute were not evaluated because candidate 1 passed first. A λ by γ sweep with seeds is also a larger grid than candidate 1's two arms.
- Substance scores (my assessment): scientific value 25/30, centrality 13/25, headroom 12/20, scale invariance 9/15, application and fit 8/10. Total 67/100. The cart-pole result is the smallest of the paper's experiments; the main results are 3D locomotion in MuJoCo.

## Chosen paper

Chosen paper: Hindsight Experience Replay (Andrychowicz et al., NIPS 2017, arXiv 1707.01495v3), bit-flipping experiment (Section 3.1, Figure 1).

Why it won: it was the first candidate to pass every gate item. Its result has two arms (DQN with and without HER) and a sharp predicted outcome, success near 1.0 with HER and near 0 without HER once n passes 13. It runs from an MIT pip package with no dataset, and it sits in robot learning and deep RL, the professor's core area.
