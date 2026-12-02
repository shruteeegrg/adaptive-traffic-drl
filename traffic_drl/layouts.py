"""Signal layouts a junction can run, shared by intake (no SUMO) and the environment.

    pairs               north + south together, then east + west together (the project's original layout)
    one_road_at_a_time  each road has its own green in turn: east, north, west, south (the usual arrangement at a
                        Kathmandu junction: about 40 s of green per road, so about 120 s of red for each)

A layout is a list of green phases; each phase lists the approach roads that share it.
"""

APPROACH_ORDER = ("east", "north", "west", "south")

LAYOUTS = {
    "pairs": [["north", "south"], ["east", "west"]],
    "one_road_at_a_time": [[a] for a in APPROACH_ORDER],
}
DEFAULT_LAYOUT = "pairs"
YELLOW_SECONDS = 3.0      # the simulator's yellow clearance between phases


# Density-rule settings per layout, each tuned on that layout's own select pool (results/tuning/rule_mixed for
# pairs, results/tuning/rule_4phase for one road at a time).
DEFAULT_RULES = {
    "pairs": {"min": 5, "max": 40, "ratio": 1.5, "gap": 1},
    "one_road_at_a_time": {"min": 5, "max": 40, "ratio": 1.5, "gap": 1},     # placeholder until tuned
}


def layout_of(plan) -> str:
    """The layout name for a `phase_plan` config value (None = pairs)."""
    if not plan:
        return DEFAULT_LAYOUT
    for name, groups in LAYOUTS.items():
        if [list(g) for g in plan] == groups:
            return name
    return "custom"


def phase_plan(layout: str):
    """The `phase_plan` config value for a layout: None for the original pairs layout (the network's own program)."""
    if layout not in LAYOUTS:
        raise ValueError(f"unknown layout '{layout}'; use {sorted(LAYOUTS)}")
    return None if layout == DEFAULT_LAYOUT else [list(g) for g in LAYOUTS[layout]]


def cycle_summary(greens, yellow: float = YELLOW_SECONDS) -> dict:
    """Cycle length and the red each phase waits, from the green of every phase."""
    cycle = sum(greens) + yellow * len(greens)
    return {"cycle_seconds": cycle, "red_seconds": [cycle - g - yellow for g in greens]}
