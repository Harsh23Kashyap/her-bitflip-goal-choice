# Ideas: HER bit-flipping

## Candidates

1. Goal choice at a fixed relabel ratio: future against final, both with k = 1 (half of replayed transitions relabeled), at n = 16. Only the goal choice changes, and it changes the fraction of replayed transitions with reward 0. One argument differs between arms. Chosen.
2. Relabel ratio on bit-flipping: final with k in {1, 4, 16}. Section 4.5 reports that k above 8 degrades manipulation results because little normal replay is left; this asks whether the same holds when the evaluation goals are uniform. Three arms, so about 1.5 times the cost of candidate 1.
3. Exploration bonus test: a count-based bonus on DQN without HER at n in {12, 16}. Section 3.1 argues such bonuses cannot help here; the paper does not test it. Needs a new reward wrapper and a sweep over n to locate the failure point, so it costs the most of the three.

## Novelty check

Not searched (quick depth). The closest paper I met in the reading is the HER paper itself: Section 4.5 and Figure 6 compare final, future, episode and random with k from 1 to 16, on pushing, sliding and pick-and-place only. It does not run the comparison on bit-flipping, and it does not report the reward-0 fraction of replay. A later paper may have done candidate 1; that is unchecked.

## Chosen hypothesis

At n = 16 with k = 1 in both arms, the future strategy reaches higher success sooner than final, measured as mean greedy success over 10 checkpoints in 50,000 steps. Mechanism: future relabels a transition with a later state of the same episode (Stable-Baselines3 includes the next state), so a larger share of replayed transitions carry reward 0, and value estimates spread outward from those transitions faster.

Outcomes that can be told apart:
- Supported: future minus final is at least the margin in PROTOCOL.md, and the measured reward-0 fraction of replay is higher under future in every seed.
- Tie: the paired difference is inside the equivalence margin. A reward-0 density gap of the measured size does not limit learning speed here.
- Reversed: final beats future by the margin. A plausible cause is that final's goals sit farther from the start, closer to the uniform evaluation goals (mean Hamming distance 8 at n = 16).
- Mechanism not supported: the success gap appears but the reward-0 fraction is not higher under future.
