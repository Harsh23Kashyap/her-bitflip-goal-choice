# src

`her_bitflip.py`: the study's training code on Stable-Baselines3 2.9.2. `SampledGoalBitFlippingEnv` samples a new target each episode, as the paper does (the library's environment fixes it at all ones). `run()` trains DQN with or without HER for one arm and seed, evaluates the greedy policy every 5,000 steps on 50 episodes, and writes `progress.jsonl` and `summary.json`.

It is sealed in `results/freeze.json`; do not edit it. The scripts in `scripts/` call it; it is not meant to be run by hand.
