import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(PKG, "src"), os.path.join(PKG, "scripts")]

import analyze  # noqa: E402
import her_bitflip  # noqa: E402
import run_extension  # noqa: E402
from prt.integrity import seal  # noqa: E402


def test_goal_is_resampled_each_episode():
    env = her_bitflip.SampledGoalBitFlippingEnv(n_bits=16)
    env.reset(seed=3)
    goals = set()
    for _ in range(20):
        obs, _ = env.reset()
        goals.add(obs["desired_goal"].tobytes())
    assert len(goals) > 1
    assert not all(np.frombuffer(g, dtype=np.int8).all() for g in goals)


def test_reward_zero_only_on_goal():
    env = her_bitflip.SampledGoalBitFlippingEnv(n_bits=4)
    obs, _ = env.reset(seed=0)
    env.state = env.desired_goal.copy()
    env.state[0] = 1 - env.state[0]
    _, reward, terminated, _, info = env.step(0)
    assert reward == 0 and terminated and info["is_success"]
    _, reward, terminated, _, _ = env.step(1)
    assert reward == -1 and not terminated


def test_run_refuses_to_overwrite(tmp_path):
    out = str(tmp_path / "run")
    s = her_bitflip.run(4, "final", 1, 0, 200, 100, 2, out, batch=16)
    assert len(json.load(open(os.path.join(out, "summary.json")))) == len(s)
    with pytest.raises(FileExistsError):
        her_bitflip.run(4, "final", 1, 0, 200, 100, 2, out, batch=16)


def test_sign_flip_p_exact():
    assert analyze.sign_flip_p([0.1] * 7) == pytest.approx(2 / 128)


def _pairs(diffs, r0_up=True):
    return [{"auc_final": 0.5, "auc_future": 0.5 + d, "r0_final": 0.05, "r0_future": 0.1 if r0_up else 0.04}
            for d in diffs]


@pytest.mark.parametrize("diffs,r0_up,verdict", [
    ([0.2, 0.15, 0.25, 0.18, 0.22, 0.2, 0.17], True, "supported"),
    ([0.2, 0.15, 0.25, 0.18, 0.22, 0.2, 0.17], False, "mechanism not supported"),
    ([-0.2, -0.15, -0.25, -0.18, -0.22, -0.2, -0.17], True, "reversed"),
    ([0.01, -0.01, 0.0, 0.005, -0.005, 0.01, -0.01], True, "tie"),
    ([0.3, -0.3, 0.25, -0.2, 0.1, -0.15, 0.05], True, "inconclusive"),
])
def test_decision_rules(diffs, r0_up, verdict):
    assert analyze.decide(_pairs(diffs, r0_up))["verdict"] == verdict


def test_extension_preflight(tmp_path):
    pkg = str(tmp_path)
    out = os.path.join(pkg, "results", "extension")
    assert run_extension.preflight(pkg, out) == ["no seal at results/freeze.json"]
    with open(os.path.join(pkg, "PROTOCOL.md"), "w") as f:
        f.write("sealed\n")
    seal(pkg, ["PROTOCOL.md"])
    assert run_extension.preflight(pkg, out) == []
    os.makedirs(out)
    assert run_extension.preflight(pkg, out) == [f"refusing to overwrite {out}"]
    with open(os.path.join(pkg, "PROTOCOL.md"), "a") as f:
        f.write("edited\n")
    assert run_extension.preflight(pkg, out) == ["sealed file changed: PROTOCOL.md"]
