# Protocol: goal choice at a fixed relabel ratio in HER bit-flipping

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01. The seal is `results/freeze.json`, which holds the sha256 of this file, the training module, the runner, the analysis script, the tests and the lockfiles. Before the seal, only the development slice in `results/exposure-ledger.md` ran; the future strategy has not run on any seed.

## Question

At n = 16 and the same relabel ratio, does choosing relabel goals from later states of the same episode (future) make DQN+HER learn faster than relabeling with the episode's last state (final, the strategy Section 3.1 of arXiv 1707.01495v3 describes for bit-flipping)?

This is not a test of HER against DQN (the baseline already shows that ordering), of k, or of the manipulation tasks.

## Hypothesis

Future with k = 1 reaches a higher mean greedy success over the 10 checkpoints of a 50,000-step run than final with k = 1. Mechanism: under future, a relabeled transition is more often relabeled with its own next state or a near one, so a larger share of replayed transitions carry reward 0, and value estimates spread from those transitions sooner. Under final, about 1 in T relabeled transitions of an episode of length T land on the goal.

## Data

No dataset. `SampledGoalBitFlippingEnv` in `src/her_bitflip.py` (a subclass of the Stable-Baselines3 2.9.2 `BitFlippingEnv`) samples the start state and the goal uniformly from {0,1}^16 every episode, from the run seed. Evaluation episodes come from a separate environment reseeded with the training seed + 100,000 at every checkpoint, so both arms of a seed face the same 50 start and goal pairs at every checkpoint.

## Evaluation cohort

- Rule fixed now: training seeds 101, 102, 103, 104, 105, 106 and 107, each run once per arm (14 runs). No seed is added, dropped or replaced after the seal.
- Development slice used before the seal: seeds 9001 and 9002 (baseline, final k = 1 and no HER) and seed 1 (a 4,000-step smoke run). None of them is in the cohort.
- Size: 7 pairs is the smallest cohort whose minimum detectable effect is at most the 0.10 margin (Analysis plan).

## Methods

- Learner: Stable-Baselines3 2.9.2 DQN with `HerReplayBuffer`, settings as in the baseline (`BASELINE_FIDELITY.md`, Ours): one hidden layer of 256 units, gamma 0.98, batch 128, Adam learning rate 0.001, Polyak tau 0.05 every 256 steps, 1 gradient step every 4 steps, epsilon from 1.0 to 0.2 over the first 5,000 steps, learning starts at 256 steps, buffer of 50,000, one torch thread.
- Treatment arm: `goal_selection_strategy="future"`, `n_sampled_goal=1` (half of each replayed minibatch relabeled). Stable-Baselines3 draws the future goal from the current transition's next state up to the episode's last state.
- Budget: 50,000 environment steps per run; greedy evaluation every 5,000 steps on 50 episodes.
- Mechanism check: at each checkpoint, the fraction of reward-0 transitions in a 1,024-transition sample from the replay buffer (`reward0_fraction` in `progress.jsonl`). It must be higher under future than under final in all 7 seeds, comparing each run's mean over its 10 checkpoints. If it is not, the verdict is "mechanism not supported" whatever the success result.
- Runner: `scripts/run_extension.py`. It refuses to start if `results/freeze.json` is missing or any sealed file changed, refuses to overwrite `results/extension/`, keeps one gzip receipt per run, and writes `results/extension-run.json`. Analysis: `scripts/analyze.py` writes `results/extension-analysis.json` and refuses to overwrite it.

## Control

Final with k = 1, the strategy the paper describes for bit-flipping, with the same seeds, budget, settings, evaluation episodes and relabel ratio. It is the strongest equally informed control for this question: the baseline slice shows it reaches 0.96 to 1.00 final success at this budget, and matching k keeps the share of relabeled data equal, so only the goal choice differs.

## Primary endpoint

Per run: mean greedy success over the 10 checkpoints (5,000 to 50,000 steps), the same kind of measure as the bottom row of the paper's Figure 6 (average test performance across training). Per seed: d = future minus final. Numerical target: a mean d of at least +0.10, which the cohort is sized to detect. On the development slice, final scored 0.560 and 0.554, so the endpoint has about 0.44 of headroom above and 0.55 below.

## Analysis plan

- Independent unit: the training seed. The 50 evaluation episodes and 10 checkpoints inside a run are averaged into that run's value and never counted as separate samples. The two arms of a seed share the evaluation episodes, so the analysis is paired by seed.
- Test: exact two-sided sign-flip permutation test on the 7 paired differences (all 128 sign patterns), alpha 0.05. Interval: 95% paired t-interval (t with 6 degrees of freedom, 2.447).
- Minimum detectable effect: the 2 development seeds of final differed by 0.006 in the endpoint, too few to estimate a spread, so I assume a per-run SD of 0.05 (a floor), hence an SD of the paired difference of 0.071. With a paired t-test at alpha 0.05 and 80% power, the minimum detectable effect is 0.101 at 6 pairs and 0.090 at 7 pairs (`results/dev/discriminating-power.json`). With all 7 differences positive, the smallest possible sign-flip p is 2/128 = 0.016.
- Discordant-pair floor: a pair is discordant if |d| is at least 0.02. With fewer than 5 discordant pairs of 7, the result is inconclusive unless the interval meets the tie rule.
- Equivalence margin: 0.10. Tie: p at least 0.05 and the whole 95% interval inside (-0.10, +0.10).
- Verdicts, in this order: inconclusive if the discordant floor fails and the tie rule does not hold; supported if p < 0.05, mean d > 0 and the mechanism check holds; mechanism not supported if p < 0.05, mean d > 0 and the check fails; reversed if p < 0.05 and mean d < 0; tie as above; inconclusive otherwise. A supported result with mean d below 0.10 is reported as smaller than the target.
- Seeds: the 7 cohort seeds fix network initialization, exploration, replay sampling and episode generation. Nothing is tuned after the seal.

## Secondary measures

- Final success at 50,000 steps per run, and the paired difference.
- First checkpoint with success at least 0.9 per run (or "not reached").
- Reward-0 fraction per checkpoint, per arm.
- Wall seconds per run, from the receipts.

## Costs

14 runs of 50,000 steps, CPU only. Final runs took 27 to 30 s each on the development slice, so about 7 minutes in total if future costs the same; future's sampling cost is unmeasured. Disk under 10 MB of results. No paid service, no download.

## Rerun tolerance

The clean rerun repeats all 14 runs from the sealed files into a new directory. Each run's endpoint must be within 0.02 of the first execution and the verdict must not change. Fixed seeds on CPU with one thread are expected to give identical numbers; that has not been checked.

## Failure handling

- A crashed or timed-out run (limit 1,800 s) keeps its receipt and its partial `progress.jsonl`; the runner continues with the other runs and `results/extension-run.json` records the failure count.
- Any failed run makes the primary result inconclusive. No silent retry: a fix is written as `AMENDMENT-1.md` and run into a new results directory, and both attempts are reported.
- If the sealed code turns out to be wrong, the result is kept, labelled, and an amendment explains the change before any new run.

## Validation scope

- A separately written validator will recompute every run's endpoint and the reward-0 means from `progress.jsonl`, recompute the sign-flip p and the interval, and check that corrupted inputs (a dropped checkpoint, a swapped arm, an edited success value) are rejected.
- The claim covers n = 16, k = 1, 50,000 steps, this DQN configuration and Stable-Baselines3's future strategy, which includes the next state. It does not cover other n, other k, the paper's DDPG schedule, other implementations of future, or the manipulation tasks.

## Unrun

- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The analysis: `cd . && environment/.venv/bin/python scripts/analyze.py`
- The clean rerun, the separately written validator, and a novelty search of later work on final against future in bit-flipping.
- A larger-budget baseline slice was not needed: the 50,000-step slice met the tolerance.
