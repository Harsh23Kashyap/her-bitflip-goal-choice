# Findings

Question: at n = 16 bits and the same relabel ratio (k = 1), does relabeling with a later state of the same episode (future) make DQN with Hindsight Experience Replay learn faster than relabeling with the episode's last state (final)? Final is the strategy Section 3.1 of arXiv 1707.01495v3 describes for bit-flipping.

## Primary result

- Verdict: supported (actual local execution, 7 seed pairs, seeds 101 to 107). The endpoint is each run's mean greedy success over 10 checkpoints (5,000 to 50,000 steps, 50 evaluation episodes at each).
- Future minus final, averaged over the 7 pairs: +0.137. All 7 paired differences are positive, from +0.092 to +0.214.
- 95% paired t-interval: +0.09998 to +0.175. The mean meets the +0.10 target, but the lower end of the interval is 0.00002 under it, so these 7 pairs do not rule out an effect just below +0.10.
- Exact two-sided sign-flip p = 2/128 = 0.016. Discordant pairs (|d| of 0.02 or more): 7 of 7, above the floor of 5.

## Control beside it

- Final with k = 1, with the same seeds, settings, budget and evaluation episodes: per-run endpoint 0.506 to 0.604 over 7 runs. Future with k = 1: 0.648 to 0.738 over 7 runs.
- Mechanism check, held in 7 of 7 seeds: the mean share of reward-0 transitions in a 1,024-transition replay sample was 0.157 to 0.163 under future and 0.066 to 0.077 under final.

## Checks

- A validator written separately, importing no producer code, passed 145 of 145 checks and rejected 15 of 15 planted corruptions (separately implemented local validation). It recomputed mean d +0.13743, the interval +0.09998 to +0.17488, p 0.015625 and the verdict.
- A clean rerun from a copy of the sealed files gave 14 of 14 runs identical at all 10 checkpoints (clean rerun). The largest endpoint difference was 0.0 against a tolerance of 0.02, and the verdict was supported both times.

## What failed

- No run failed: 14 of 14 runs exited 0 and none timed out. No amendment was needed.
- The sealed runner wrote its run record without 4 keys the stage card asked for (command, started, finished, receipts). Its bytes are kept unchanged in `results/extension-run.runner.json`; `results/extension-run.json` adds the 4 keys and changes no runner value.
- The lower end of the interval misses the target by 0.00002, as stated above.

## Limits

- The gain is in learning speed; the final level barely differs. A print-only read of the stored progress logs, with no stored script (authored diagnostic), gives success at 50,000 steps of 0.94 to 1.00 under final and 0.98 to 1.00 under future. The paired difference runs from -0.02 to +0.06, mean +0.02, over 7 pairs.
- Scope: n = 16, k = 1, 50,000 steps per run, one DQN configuration in Stable-Baselines3 2.9.2, CPU with one thread. If bit-flipping used the paper's full DDPG schedule, this budget is about 1/50 of it. Other n, other k, the paper's DDPG setup and the manipulation tasks are not covered.
- Stable-Baselines3's future strategy can draw the transition's own next state as the goal, which makes that relabeled transition carry reward 0. An implementation that leaves the next state out may show a smaller gap; that is untested here.
- The paper compares final and future only on the manipulation tasks (Section 4.5, Figure 6), where future with k = 4 or 8 is best and k changes along with the strategy. This result points the same way on bit-flipping at a fixed k. It is not a check of Figure 6.
- 7 seeds. The minimum detectable effect of 0.090 rests on an assumed per-run SD floor of 0.05, because 2 development seeds were too few to estimate a spread. The observed SD of the paired differences was 0.040.
- Later work was not searched, so this comparison may already be published.

## Unrun

- The secondary measures from a stored script: success at 50,000 steps, first checkpoint at 0.9 or more, reward-0 share per checkpoint, wall seconds per run. No script or command exists yet; the inputs are `results/extension/n16-*/progress.jsonl` and the receipts.
- A novelty search of later work on final against future in bit-flipping.
- Other n, other k, and the paper's full DDPG schedule.
