"""Signal layouts a junction can run, shared by intake (no SUMO) and the environment.

    pairs               north + south together, then east + west together (the project's original layout)
    one_road_at_a_time  each road has its own green in turn: east, north, west, south (the usual arrangement at a
                        Kathmandu junction: about 40 s of green per road, so about 120 s of red for each)

    t_major_together    three-way junction (east and west through road, south side road): east + west together,
                        then south alone
    t_one_road_at_a_time  three-way junction, each road its own green: east, west, south

A layout is a list of green phases; each phase lists the approach roads that share it. A layout belongs to one
junction shape (`JUNCTIONS`), so a layout name also says which shape of junction the plan is for.
"""

APPROACH_ORDER = ("east", "north", "west", "south")

LAYOUTS = {
    "pairs": [["north", "south"], ["east", "west"]],
    "one_road_at_a_time": [[a] for a in APPROACH_ORDER],
    "t_major_together": [["east", "west"], ["south"]],
    "t_one_road_at_a_time": [["east"], ["west"], ["south"]],
}

# Junction shapes: the roads, the SUMO files, and every movement a vehicle can make from each road (route id and the
# edges it drives). A road with no "straight" (the side road of a T) splits its traffic between its two turns.
JUNCTIONS = {
    "four_way": {
        "label": "Four-way junction", "layouts": ["pairs", "one_road_at_a_time"],
        "approaches": ("east", "north", "west", "south"),
        "edges": {"east": "B1A1", "north": "B2A1", "west": "B3A1", "south": "B4A1"},
        "sumocfg": "intersection.sumocfg",
        "movements": {
            "east": {"straight": ("east_west", "B1A1 A1B3"), "right": "B1A1 A1B2", "left": "B1A1 A1B4"},
            "west": {"straight": ("west_east", "B3A1 A1B1"), "right": "B3A1 A1B4", "left": "B3A1 A1B2"},
            "north": {"straight": ("north_south", "B2A1 A1B4"), "right": "B2A1 A1B3", "left": "B2A1 A1B1"},
            "south": {"straight": ("south_north", "B4A1 A1B2"), "right": "B4A1 A1B1", "left": "B4A1 A1B3"}},
    },
    "three_way": {
        "label": "Three-way (T) junction", "layouts": ["t_major_together", "t_one_road_at_a_time"],
        "approaches": ("east", "west", "south"),
        "edges": {"east": "B1A1", "west": "B3A1", "south": "B4A1"},
        "sumocfg": "t_junction.sumocfg",
        "movements": {
            "east": {"straight": ("east_west", "B1A1 A1B3"), "left": "B1A1 A1B4"},
            "west": {"straight": ("west_east", "B3A1 A1B1"), "right": "B3A1 A1B4"},
            "south": {"right": "B4A1 A1B1", "left": "B4A1 A1B3"}},
    },
}
DEFAULT_LAYOUT = "pairs"
YELLOW_SECONDS = 3.0      # the simulator's yellow clearance between phases


# Density-rule settings per layout, each tuned on that layout's own select pool (results/tuning/rule_mixed for
# pairs, results/tuning/rule_4phase for one road at a time).
DEFAULT_RULES = {
    "pairs": {"min": 5, "max": 40, "ratio": 1.5, "gap": 1},
    "one_road_at_a_time": {"min": 5, "max": 90, "ratio": 4, "gap": 1},
    # three-way layouts: the matching four-way settings, NOT tuned on a T junction yet (see `advise-day --tune-rule`)
    "t_major_together": {"min": 5, "max": 40, "ratio": 1.5, "gap": 1},
    "t_one_road_at_a_time": {"min": 5, "max": 90, "ratio": 4, "gap": 1},
}


def junction_of(layout: str) -> str:
    """The junction shape a layout belongs to."""
    for key, j in JUNCTIONS.items():
        if layout in j["layouts"]:
            return key
    raise ValueError(f"unknown layout '{layout}'; use {sorted(LAYOUTS)}")


def approaches_of(layout: str) -> tuple:
    """The roads of the junction this layout is for, in display order."""
    return JUNCTIONS[junction_of(layout)]["approaches"]


def default_layout_of(junction: str) -> str:
    return JUNCTIONS[junction]["layouts"][0]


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


def approach_edges(layout: str) -> list:
    """The environment's `approaches:` config value for the junction a layout belongs to."""
    j = JUNCTIONS[junction_of(layout)]
    return [{"name": a, "incoming_edge": j["edges"][a]} for a in j["approaches"]]


def cycle_summary(greens, yellow: float = YELLOW_SECONDS) -> dict:
    """Cycle length and the red each phase waits, from the green of every phase."""
    cycle = sum(greens) + yellow * len(greens)
    return {"cycle_seconds": cycle, "red_seconds": [cycle - g - yellow for g in greens]}
