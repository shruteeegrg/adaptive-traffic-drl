"""Density rule and learned agent working together.

Both the rule and the trained DQN answer the same question every few seconds: stay on this green or move on. The hybrid
lets each do what it is good at:

  mode "guard"  the rule's safety limits always hold (never leave a green before `min_green`, always leave at
                `max_green` when someone waits, skip a phase nobody is waiting for); in between the DQN decides.
  mode "band"   where the traffic makes the answer clear (the current road has emptied, or another road holds more
                than `ratio` times its vehicles, or max green) the rule decides; in the grey area between, the DQN decides.

Either way the DQN can only act inside the limits the rule enforces, so it cannot hold a short green too short for
people to cross or starve a road. Whether it actually does better than the rule alone is measured, not assumed
(see `traffic-drl compare` with a `hybrid:` controller).
"""

import numpy as np

from traffic_drl.baseline.actuated import DensityActuatedAgent


class HybridAgent:
    def __init__(self, rule: DensityActuatedAgent, learner, mode: str = "guard"):
        if mode not in ("guard", "band"):
            raise ValueError("hybrid mode must be guard or band")
        self.rule, self.learner, self.mode = rule, learner, mode

    def attach(self, env) -> "HybridAgent":
        self.rule.attach(env)
        return self

    def act(self, state, greedy: bool = True) -> int:
        r = self.rule
        s = np.asarray(state, dtype=np.float64)
        demand = r._demand(s)
        n = len(r.groups)
        current = int(np.argmax(s[r.phase_idx:r.phase_idx + n]))
        elapsed = s[r.elapsed_idx] * r.elapsed_scale
        counts = [float(demand[g].sum()) for g in r.groups]
        cur_q = counts[current]
        waiting = [(current + k) % n for k in range(1, n)]
        nxt = next((p for p in waiting if counts[p] > 0), None)
        if elapsed < r.min_green or nxt is None:
            return current                                   # too early to leave, or nobody else is waiting
        if elapsed >= r.max_green:
            return nxt
        if self.mode == "band" and (cur_q <= r.gap_queue or max(counts[p] for p in waiting) > r.ratio * cur_q):
            return nxt                                       # a clear case: the rule decides
        want = int(self.learner.act(state, greedy=True))
        return current if want == current else nxt           # the DQN decides, but only between the road in use and the next one with vehicles

    def reset(self) -> None:
        self.rule.reset()
