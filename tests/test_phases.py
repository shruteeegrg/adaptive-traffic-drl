"""A junction that serves one road at a time (four phases): fixed timer, density rule and the environment."""
import os

import numpy as np
import pytest

from traffic_drl.baseline import DensityActuatedAgent, FixedTimeAgent

ROOT = os.path.join(os.path.dirname(__file__), "..")
CONFIG4 = os.path.join(ROOT, "configs", "dqn_v_dqfd_4ph.yaml")
NAMES = ["east", "north", "west", "south"]


def _config(plan=None):
    cfg = {"approaches": [{"name": n, "incoming_edge": "x"} for n in NAMES],
           "state": {"features": ["queue", "phase", "phase_elapsed"]}}
    if plan:
        cfg["phase_plan"] = plan
    return cfg


def _state(agent, queues, phase, elapsed, n_phases):
    one_hot = np.zeros(n_phases)
    one_hot[phase] = 1
    return np.concatenate([np.asarray(queues) / agent.queue_scale, one_hot, [elapsed / agent.elapsed_scale]])


def _rule(plan, **kw):
    return DensityActuatedAgent.from_config(_config(plan), min_green=10, max_green=40, ratio=1.5, gap_queue=0, **kw)


ONE_AT_A_TIME = [["east"], ["north"], ["west"], ["south"]]


def test_fixed_timer_gives_each_phase_its_own_green():
    agent = FixedTimeAgent(green_steps=[2, 1, 3, 1])
    assert agent.n_actions == 4
    assert [agent.act() for _ in range(8)] == [0, 0, 1, 2, 2, 2, 3, 0]


def test_rule_with_four_phases_goes_to_the_next_road_that_has_vehicles():
    rule = _rule(ONE_AT_A_TIME)
    # east is green and empty after its minimum; north is empty, west has vehicles -> skip north, go to west
    s = _state(rule, [0, 0, 6, 2], 0, 20, 4)
    assert rule.act(s) == 2
    # nobody else is waiting -> stay
    assert rule.act(_state(rule, [5, 0, 0, 0], 0, 20, 4)) == 0


def test_rule_with_four_phases_respects_minimum_and_maximum_green():
    rule = _rule(ONE_AT_A_TIME)
    assert rule.act(_state(rule, [0, 9, 9, 9], 0, 5, 4)) == 0      # before the minimum: stay even though east is empty
    assert rule.act(_state(rule, [30, 1, 0, 0], 0, 40, 4)) == 1    # maximum reached and north waits: move on
    assert rule.act(_state(rule, [30, 1, 0, 0], 0, 20, 4)) == 0    # not a reason to leave yet


def test_rule_switches_early_when_another_road_holds_much_more():
    rule = _rule(ONE_AT_A_TIME)
    assert rule.act(_state(rule, [4, 0, 9, 0], 0, 15, 4)) == 2     # west has 9 > 1.5 x 4: leave now; north is empty, so skip it


def test_rule_with_two_phases_is_unchanged():
    rule = _rule(None)
    assert rule.act(_state(rule, [0, 6, 0, 6], 1, 20, 2)) == 0      # east-west is green and empty, north-south waits


@pytest.fixture()
def env4(monkeypatch):
    real = pytest.importorskip("traci")
    from traffic_drl.env import TraciEnv, traci_env

    monkeypatch.setattr(traci_env, "traci", real)     # some older tests leave a fake traci installed

    env = TraciEnv(CONFIG4, scenario=os.path.join(ROOT, "configs", "scenarios", "low_traffic.yaml"))
    yield env
    env.close()


def test_environment_builds_one_green_per_road(env4):
    import traci

    assert env4.n_actions == 4 and env4.green_approaches(1) == ["north"]
    env4.reset()
    program = traci.trafficlight.getAllProgramLogics("A1")[-1]
    states = [p.state for p in program.phases]
    assert len(states) == 8
    links = traci.trafficlight.getControlledLinks("A1")
    for i, road in enumerate(NAMES):
        green = states[2 * i]
        lanes = {links[k][0][0].rsplit("_", 1)[0] for k, c in enumerate(green) if c in "Gg"}
        assert len(lanes) == 1                                         # only one approach has green in each phase
        assert set(states[2 * i + 1]) <= {"y", "r"} and "y" in states[2 * i + 1]


def test_environment_steps_through_the_phases_with_a_yellow_between(env4):
    env4.reset()
    for action in (1, 2, 3, 0):
        state, reward, done, info = env4.step(action)
    assert info["switches"] == 4 and state.shape == (env4.state_size,)
    assert env4.snapshot()["green_approaches"] == ["east"]
    with pytest.raises(ValueError):
        env4.step(4)


def test_plan_must_name_every_approach(tmp_path):
    pytest.importorskip("traci")
    from traffic_drl.env import TraciEnv

    bad = tmp_path / "bad.yaml"
    bad.write_text(f"extends: {os.path.join(ROOT, 'configs', 'dqn_v_dqfd.yaml')}\nphase_plan: [[east], [north]]\n")
    with pytest.raises(ValueError):
        TraciEnv(str(bad))
