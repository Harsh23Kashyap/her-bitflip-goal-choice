"""DQN with and without HER on bit-flipping (arXiv 1707.01495v3, Section 3.1), on Stable-Baselines3 2.9.2."""
import argparse
import json
import os
import sys
import time

import numpy as np
from stable_baselines3 import DQN, HerReplayBuffer
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.envs import BitFlippingEnv

TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "toolkit"))
sys.path.insert(0, TOOLKIT)
from prt.integrity import open_new  # noqa: E402

EVAL_SEED_OFFSET = 100_000


class SampledGoalBitFlippingEnv(BitFlippingEnv):
    """The paper samples the target state every episode; SB3 fixes it at all ones."""

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed, options=options)
        self.desired_goal = self._obs_space.sample()
        return self._get_obs(), {}


def evaluate(model, env, episodes, seed):
    # Reseeding gives every checkpoint, and every arm with this seed, the same start and goal pairs.
    wins = 0
    for i in range(episodes):
        obs, _ = env.reset(seed=seed if i == 0 else None)
        done, info = False, {}
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, _, terminated, truncated, info = env.step(int(action))
            done = terminated or truncated
        wins += bool(info.get("is_success"))
    return wins / episodes


def reward_zero_fraction(model, batch):
    samples = model.replay_buffer.sample(batch, env=model._vec_normalize_env)
    return float((samples.rewards.cpu().numpy() == 0).mean())


def curve_auc(points):
    return float(np.mean([p["success"] for p in points]))


class EvalLog(BaseCallback):
    def __init__(self, env, every, episodes, eval_seed, log, batch):
        super().__init__()
        self.env, self.every, self.episodes, self.eval_seed = env, every, episodes, eval_seed
        self.log, self.batch, self.points, self.t0 = log, batch, [], time.time()

    def _on_step(self):
        if self.num_timesteps % self.every == 0:
            rec = {
                "step": self.num_timesteps,
                "success": evaluate(self.model, self.env, self.episodes, self.eval_seed),
                "reward0_fraction": reward_zero_fraction(self.model, self.batch),
                "wall_s": round(time.time() - self.t0, 2),
            }
            self.points.append(rec)
            self.log.write(json.dumps(rec) + "\n")
            self.log.flush()
        return True


def build(n_bits, strategy, k, seed, steps):
    extra = {}
    if strategy != "none":
        extra = dict(replay_buffer_class=HerReplayBuffer,
                     replay_buffer_kwargs=dict(n_sampled_goal=k, goal_selection_strategy=strategy))
    cycle = 16 * n_bits  # one paper cycle: 16 full-length episodes
    return DQN("MultiInputPolicy", SampledGoalBitFlippingEnv(n_bits=n_bits), policy_kwargs=dict(net_arch=[256]),
               gamma=0.98, batch_size=128, learning_rate=1e-3, buffer_size=steps, learning_starts=cycle,
               target_update_interval=cycle, tau=0.05, exploration_final_eps=0.2, seed=seed, device="cpu",
               verbose=0, **extra)


def run(n_bits, strategy, k, seed, steps, eval_every, eval_episodes, out_dir, batch=1024):
    if steps % eval_every:
        raise ValueError("steps must be a multiple of eval_every")
    started = time.time()
    model = build(n_bits, strategy, k, seed, steps)
    eval_env = SampledGoalBitFlippingEnv(n_bits=n_bits)
    with open_new(os.path.join(out_dir, "progress.jsonl"), "x") as log:
        cb = EvalLog(eval_env, eval_every, eval_episodes, seed + EVAL_SEED_OFFSET, log, batch)
        model.learn(total_timesteps=steps, callback=cb)
    import stable_baselines3, torch, gymnasium
    summary = {
        "n_bits": n_bits, "strategy": strategy, "k": k, "seed": seed, "steps": steps,
        "eval_every": eval_every, "eval_episodes": eval_episodes,
        "final_success": cb.points[-1]["success"], "auc": curve_auc(cb.points),
        "reward0_fraction_final": cb.points[-1]["reward0_fraction"],
        "wall_seconds": round(time.time() - started, 2),
        "versions": {"stable_baselines3": stable_baselines3.__version__, "torch": torch.__version__,
                     "gymnasium": gymnasium.__version__, "numpy": np.__version__},
    }
    with open_new(os.path.join(out_dir, "summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    return summary


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--n-bits", type=int, required=True)
    p.add_argument("--strategy", choices=["none", "final", "future"], required=True)
    p.add_argument("--k", type=int, default=1)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--steps", type=int, required=True)
    p.add_argument("--eval-every", type=int, required=True)
    p.add_argument("--eval-episodes", type=int, default=100)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    s = run(a.n_bits, a.strategy, a.k, a.seed, a.steps, a.eval_every, a.eval_episodes, a.out)
    print(json.dumps(s))


if __name__ == "__main__":
    main()
