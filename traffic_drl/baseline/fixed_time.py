"""Fixed-time signal controller: the baseline the DQN is measured against.

Cycles NS-green / EW-green with a constant green duration (default 42 s,
matching the network's own signal plan in intersection.net.xml). It has the
same act() interface as the learning agents, so the same evaluate() loop
and metrics apply -- an apples-to-apples comparison.

act() is called once per env step; a non-switching step advances the
simulation `step_length` seconds, so `green_steps` calls = that many seconds
of green (the yellow clearance is inserted by the environment on the switch).
"""


class FixedTimeAgent:
    def __init__(self, green_steps=42, n_actions: int = 2):
        """`green_steps` is one number for every phase, or a list with one number per phase (a plan such as
        40 s for one road and 30 s for the next)."""
        self.green_steps = green_steps
        self.n_actions = len(green_steps) if isinstance(green_steps, (list, tuple)) else n_actions
        self._phase = 0
        self._count = 0

    def _steps(self) -> int:
        return self.green_steps[self._phase] if isinstance(self.green_steps, (list, tuple)) else self.green_steps

    def act(self, state=None, greedy: bool = True) -> int:
        if self._count >= self._steps():
            self._phase = (self._phase + 1) % self.n_actions
            self._count = 0
        self._count += 1
        return self._phase

    def reset(self) -> None:
        self._phase, self._count = 0, 0
