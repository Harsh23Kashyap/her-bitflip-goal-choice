# Substance

## What an expert learns

On bit-flipping at n = 16 with the relabel ratio held at k = 1, drawing hindsight goals from later states of the episode instead of its last state raised mean greedy success over 10 checkpoints by +0.137 (7 of 7 seed pairs positive, 95% interval +0.09998 to +0.175), with a reward-0 share of replay of 0.157 to 0.163 against 0.066 to 0.077, while both arms ended at 0.94 to 1.00 success by 50,000 steps.

## Strongest objection

The gap may come from a Stable-Baselines3 detail more than from goal choice in general. Its future strategy can draw the transition's own next state as the goal, which hands that relabeled transition a reward of 0, so the speed gain may track the reward-0 share rather than the use of later states. An implementation that leaves the next state out, or a final arm with a larger k that matches future's reward-0 share, was not run. The gain is also in speed only: at 50,000 steps the paired difference in success is -0.02 to +0.06 (mean +0.02, from a print-only read), and the lower end of the interval is 0.00002 under the +0.10 target.

## Auditor verdict

Accept (2026-12-02, rechecked after the site fix). The primary result was fixed in a sealed protocol before the cohort ran, holds in 7 of 7 seed pairs, passes a separately written validator and repeats exactly in a clean rerun, and its limits (speed only, an interval lower end 0.00002 under the target, the untested next-state detail) are stated beside it. Details and the one open release point are in AUDIT.md.
