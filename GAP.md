# Gap: HER bit-flipping (arXiv 1707.01495v3)

## Demonstrated

- Task (Section 3.1, Appendix A): states and goals in {0,1}^n, action i flips bit i, reward -1 unless the state equals the goal, start and goal sampled uniformly every episode, episode length n, success if the goal is reached at any step.
- Result (Figure 1): DQN alone solves n ≤ 13; DQN with HER solves n up to 50. One curve per method, with no seeds, error bars or per-n budget stated, and the relabeling strategy behind the figure not stated (Section 3.1 describes final: replay once more with the episode's last state as the goal).
- Assumptions: an off-policy learner, and a map m from states to goals (the identity here).
- The strategy comparison (Section 4.5, Figure 6: final, future, episode, random, k from 1 to 16) is on the three MuJoCo manipulation tasks only. Future with k = 4 or 8 is best there, and Figure 6's bottom row scores each setting by average test performance across all training epochs.

## Reproducible here

- Bit-flipping at n = 16 with Stable-Baselines3 2.9.2 DQN on CPU, at about 1/50 of the paper's DDPG schedule (50,000 steps per run). Measured: a 4,000-step smoke run with HER spent 8.3 s in training and evaluation (about 480 steps per second at a machine load average near 300); the 50,000-step run without HER took 26.6 s.
- Not reproducible here: the manipulation results (Figures 3 to 6), which need MuJoCo and, per Appendix A, 2.5 to 6 hours on 8 CPU cores per run.

## Weakness

- The n ≤ 13 boundary comes from a single unstated budget with no spread across seeds.
- Figure 1 does not name its relabeling strategy, and the strategy comparison never touches bit-flipping.
- The mechanism is stated as replay "rewards different from -1" (Section 3.1), but the paper never measures the fraction of replayed transitions that carry reward 0. Under final, a relabeled transition gets reward 0 only if it lands on the episode's last state: about 1 of every T relabeled transitions in an episode of length T, plus revisits. Under future the goal is a later state of the same episode, so more relabeled transitions land on their goal. Whether that density limits learning speed is untested.
- Exploration bonuses are argued not to help on this task (Section 3.1) but not tested.

## Prior work

- The paper's own Figure 6 compares final and future, but only on manipulation and with k varying, so the relabel ratio changes along with the goal choice.
- Stable-Baselines3 documents that its future strategy includes the current transition, which differs from other implementations (docstring in `her_replay_buffer.py` at commit 0cdcd200).
- Later work was not searched (quick depth), so I do not know whether a later paper already ran final against future on bit-flipping at a fixed ratio.

## Outcomes

- Useful: at n = 16 and k = 1 for both, future beats final on mean success over checkpoints by at least the margin in PROTOCOL.md, and its replay holds a higher reward-0 fraction in every seed.
- Tie: the paired difference sits inside the equivalence margin. Then a reward-0 density gap of this size does not limit learning speed here.
- Failure: final beats future by the margin, or the reward-0 fraction is not higher under future (the manipulation did not change the quantity the hypothesis names), or the baseline ordering does not show at this budget, in which case the extension says nothing.
