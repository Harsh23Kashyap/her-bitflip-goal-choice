# Baseline fidelity: HER bit-flipping (arXiv 1707.01495v3, Section 3.1, Figure 1)

Reported, Ours and Tolerance were written on 2026-12-01 before the baseline ran. Verdict was added after.

## Reported

- Figure 1 (page 3) and Section 3.1: success rate against the number of bits n, DQN and DQN+HER. Text: "DQN without HER can only solve the task for n ≤ 13 while DQN with HER easily solves the task for n up to 50."
- My reading of the plot (approximate): at n = 16, DQN is at about 0 and DQN+HER at about 1.0.
- Appendix A: one hidden layer of 256 units, episode length n, success if the goal state is reached at any timestep, other settings as in the DDPG experiments (Adam, learning rate 0.001, gamma 0.98, minibatch 128, buffer 10^6, target decay 0.95 per cycle, 16 episodes and 40 optimization steps per cycle, 200 epochs of 50 cycles).
- Not reported: seeds, error bars, training budget per n, and the replay strategy and k behind Figure 1. Section 3.1 describes the final strategy.

## Ours

- Released outputs: the authors released code (OpenAI Baselines) but no bit-flipping outputs, logs or checkpoints, so this is a small fresh run on a development slice, not a replay.
- Code: Stable-Baselines3 2.9.2 DQN and HerReplayBuffer, `src/her_bitflip.py`. The environment subclass samples a new target every episode, as the paper does; SB3 alone fixes it at all ones.
- Development slice: n = 16 only; DQN without HER on seed 9001; DQN+HER (final, k = 1) on seeds 9001 and 9002. Seeds 9001 and 9002 are not in the evaluation cohort.
- Budget: 50,000 environment steps per run (about 3,100 episodes of 16 steps at most). If the paper ran its full DDPG schedule, it used 160,000 episodes per n, about 50 times more. This cap is the largest difference.
- Evaluation: greedy policy every 5,000 steps on 50 episodes from a fixed evaluation seed (training seed + 100,000).
- Settings as in the paper: net_arch [256], gamma 0.98, batch 128, Adam learning rate 0.001, target update by Polyak decay 0.95 (tau 0.05) once per 256 steps (one cycle of 16 full episodes at n = 16).
- Settings that differ or are not stated in the paper: 1 gradient step every 4 environment steps (SB3 default; the paper's cycle gives about 40 per 256, so 0.16 against our 0.25); epsilon-greedy decaying from 1.0 to 0.2 over the first 10% of steps (the paper gives 20% random actions for DDPG only); buffer size equal to the step budget, so nothing is evicted, as with the paper's 10^6 buffer; no input normalization and no clipping of Q targets; the Q-network input holds the state twice (observation and achieved_goal) plus the goal; learning starts after 256 steps; torch limited to 1 thread.

## Tolerance

- The ordering counts as reproduced on this slice if both hold at 50,000 steps: (1) DQN without HER has final success at most 0.10; (2) every DQN+HER seed has final success at least 0.50 and at least 0.40 above the DQN run.
- Each final success is an estimate from 50 episodes. Its 95% binomial half-width is at most 0.14 (at p = 0.5), so a gap of 0.40 cannot come from evaluation noise alone.
- Not part of the tolerance: matching the paper's level of about 1.0 for DQN+HER. The budget is about 50 times smaller, so a lower level with the right ordering counts as within tolerance, and the level is reported as is.
- If condition 2 fails, the discrepancy decision is: no change to code or settings, record the result, and treat the budget as too small; the extension is not run until a larger-budget slice passes (command recorded under Unrun in PROTOCOL.md).

## Verdict

Within tolerance on the development slice (actual local execution, 2026-12-01, `scripts/run_baseline.py` through `prt heavy`; receipts in `results/baseline-dev/receipts/`, per-checkpoint logs in `results/baseline-dev/<run>/progress.jsonl`).

| Run (n = 16, 50,000 steps) | Final success (50 episodes) | Mean success over 10 checkpoints | Reward-0 fraction of replay at the end | Wall time |
|---|---|---|---|---|
| DQN without HER, seed 9001 | 0.00 | 0.000 | 0.000 | 26.6 s |
| DQN+HER final k = 1, seed 9001 | 1.00 | 0.560 | 0.088 | 28.1 s |
| DQN+HER final k = 1, seed 9002 | 0.96 | 0.554 | 0.093 | 30.2 s |

- Condition 1 holds: DQN without HER stays at 0 of 50 at every checkpoint, and its replay holds no reward-0 transition in any 1,024-transition sample.
- Condition 2 holds: both HER seeds end at 0.96 or above, at least 0.96 above the DQN run.
- The HER level also matches the paper's reading of about 1.0 at n = 16, at about 1/50 of the paper's budget. This is 1 DQN seed and 2 HER seeds; it shows the ordering, not a seed spread.
- The HER curves pass 0.4 near 20,000 steps and 0.9 near 40,000 steps in both seeds, so mean checkpoint success sits near 0.56 with room on both sides, which the extension endpoint needs.
