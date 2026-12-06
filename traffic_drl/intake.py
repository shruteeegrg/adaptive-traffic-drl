"""Junction intake: turn a client's description of their traffic into a scenario the simulator can run.

A client does not write SUMO route files. They fill in a short spec (YAML or a dict): traffic counts per
approach road (constant, or a sequence of time periods), the vehicle mix and the share of turning vehicles.
`build_scenario` validates it and writes a route file plus a scenario YAML in the same format as
configs/scenarios/*.yaml, so the result drops straight into `traffic-drl compare`, `evaluate` and the demo.

    name: my_junction
    duration_minutes: 30            # used when `demand` is a single set of rates
    vehicle_mix: mixed              # cars | mixed | {motorcycle: 0.5, car: 0.3, bus: 0.1, goods: 0.1}
    turns: {left: 0.1, right: 0.1}  # share of each approach's vehicles turning (default: all straight)
    demand:                         # vehicles per hour on each approach road
      east: 600
      north: 900
      west: 600
      south: 900
    phases: one_road_at_a_time      # how the signal runs: pairs (north+south, then east+west) | one_road_at_a_time
    current_plan:                   # optional: the junction's present timing, the baseline to beat
      green_seconds: 40             # one number for every road, or {east: 40, north: 35, west: 40, south: 35}
    # ...or demand as time periods (a rush hour that builds, a tidal swing):
    # demand:
    #   - {minutes: 15, east: 300, north: 1100, west: 300, south: 1100}
    #   - {minutes: 15, east: 1100, north: 300, west: 1100, south: 300}

Scope (stated, not hidden): the junction itself is the project's single four-way, one-lane-per-road layout;
intake describes the demand on it and how its signal runs (see traffic_drl.layouts). Other junction
geometries need a new network file.
"""

import os
from pathlib import Path

import yaml

from traffic_drl import layouts

APPROACHES = ("east", "north", "west", "south")
# The movements from every road (route ids and edges) live with the junction shapes in layouts.JUNCTIONS, because they
# depend on the shape: the four-way network is configs/intersection.net.xml, the three-way one configs/t_junction.net.xml
# (B1 = east, B2 = north, B3 = west, B4 = south in both).

# Vehicle types (same physical parameters as scripts/generate_routes.py; plausible SUMO values, not measured).
VTYPES = {
    "motorcycle": 'accel="3.0" decel="5.0" sigma="0.5" length="2.2" width="0.8" minGap="1.0" maxSpeed="13.9" vClass="motorcycle"',
    "car": 'accel="2.6" decel="4.5" sigma="0.5" length="5" minGap="2.5" maxSpeed="13.9"',
    "bus": 'accel="1.2" decel="4.0" sigma="0.5" length="12" width="2.5" minGap="2.5" maxSpeed="11.0" vClass="bus"',
    "goods": 'accel="2.0" decel="4.0" sigma="0.5" length="6.5" width="2.1" minGap="2.5" maxSpeed="12.5" vClass="delivery"',
}
MIXED = {"motorcycle": 0.62, "car": 0.22, "bus": 0.08, "goods": 0.08}   # the Kathmandu-style assumption used elsewhere
SATURATION_FLOW = 1800.0   # veh/h of green for one lane of cars: the usual planning figure (an assumption)
MAX_RATE_PER_APPROACH = 1500.0   # what the web form accepts per road (a single lane cannot carry more)
MAX_DEMAND = 3000.0        # veh/h per approach; above this a typo is more likely than a real single-lane road


class SpecError(ValueError):
    """The junction spec is not usable; the message says what to fix."""


def load_spec(path: str) -> dict:
    with open(path) as f:
        spec = yaml.safe_load(f)
    if not isinstance(spec, dict):
        raise SpecError(f"{path}: expected a YAML mapping with at least `name` and `demand`")
    return spec


def _rates(entry: dict, where: str, roads: tuple = APPROACHES) -> dict:
    unknown = set(entry) - set(roads) - {"minutes"}
    if unknown:
        raise SpecError(f"{where}: unknown keys {sorted(unknown)}; use {list(roads)}"
                        + (" and `minutes`" if "minutes" in entry else ""))
    rates = {}
    for a in roads:
        value = entry.get(a, 0)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise SpecError(f"{where}: {a} must be a number of vehicles per hour, got {value!r}")
        if value < 0 or value > MAX_DEMAND:
            raise SpecError(f"{where}: {a} = {value} veh/h is outside 0 to {MAX_DEMAND:g}")
        rates[a] = float(value)
    return rates


def _periods(spec: dict, roads: tuple = APPROACHES) -> list:
    """[(minutes, {approach: veh/h})] from either demand form; `roads` are the roads of the junction."""
    demand = spec.get("demand")
    if demand is None:
        raise SpecError("the spec needs a `demand` section")
    if isinstance(demand, dict):
        minutes = spec.get("duration_minutes", 30)
        if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or minutes <= 0:
            raise SpecError("duration_minutes must be a positive number")
        return [(float(minutes), _rates(demand, "demand", roads))]
    if isinstance(demand, list) and demand:
        periods = []
        for i, entry in enumerate(demand, start=1):
            where = f"demand period {i}"
            if not isinstance(entry, dict) or "minutes" not in entry:
                raise SpecError(f"{where}: each period needs `minutes` and the rates per approach")
            minutes = entry["minutes"]
            if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or minutes <= 0:
                raise SpecError(f"{where}: minutes must be a positive number")
            periods.append((float(minutes), _rates(entry, where, roads)))
        return periods
    raise SpecError("`demand` must be a mapping of approach -> veh/h, or a non-empty list of periods")


def _mix(spec: dict) -> dict:
    mix = spec.get("vehicle_mix", "cars")
    if mix == "cars":
        return {"car": 1.0}
    if mix == "mixed":
        return dict(MIXED)
    if isinstance(mix, dict):
        unknown = set(mix) - set(VTYPES)
        if unknown:
            raise SpecError(f"vehicle_mix: unknown types {sorted(unknown)}; use {list(VTYPES)}")
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 for v in mix.values()):
            raise SpecError("vehicle_mix: shares must be non-negative numbers")
        total = sum(mix.values())
        if abs(total - 1.0) > 0.01:
            raise SpecError(f"vehicle_mix: shares must add up to 1, they add up to {total:g}")
        return {k: v / total for k, v in mix.items() if v > 0}
    raise SpecError("vehicle_mix must be 'cars', 'mixed' or a mapping of type -> share")


def _turns(spec: dict) -> tuple:
    t = spec.get("turns") or {}
    unknown = set(t) - {"left", "right"}
    if unknown:
        raise SpecError(f"turns: unknown keys {sorted(unknown)}; use left and right")
    left, right = t.get("left", 0.0), t.get("right", 0.0)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 for v in (left, right)) or left + right >= 1:
        raise SpecError("turns: left and right must be non-negative shares that add up to less than 1")
    return float(left), float(right)


def check_name(name) -> str:
    if not isinstance(name, str) or not name or not all(c.isalnum() or c in "_-" for c in name):
        raise SpecError("`name` must be letters, digits, '_' or '-' (it becomes a file name)")
    return name


def _layout(spec: dict) -> str:
    layout = spec.get("phases", layouts.DEFAULT_LAYOUT)
    if layout not in layouts.LAYOUTS:
        raise SpecError(f"phases must be one of {sorted(layouts.LAYOUTS)}, got {layout!r}")
    wanted = spec.get("junction")
    if wanted is not None and wanted != layouts.junction_of(layout):
        raise SpecError(f"junction is {wanted!r} but the phases {layout!r} are for a {layouts.junction_of(layout)!r} junction; "
                        f"for {wanted!r} use one of {layouts.JUNCTIONS.get(wanted, {}).get('layouts', 'a known junction: ' + str(sorted(layouts.JUNCTIONS)))}")
    return layout


def _current_plan(spec: dict, layout: str):
    """The junction's present green per phase in seconds (a list in phase order), or None when not given.
    `green_seconds` is one number for all roads or a mapping road -> seconds; with the pairs layout a pair
    takes the value of its first road (north for north+south, east for east+west)."""
    plan = spec.get("current_plan")
    if plan is None:
        return None
    if not isinstance(plan, dict) or set(plan) - {"green_seconds"} or "green_seconds" not in plan:
        raise SpecError("current_plan must be {green_seconds: ...}")
    g = plan["green_seconds"]
    if isinstance(g, (int, float)) and not isinstance(g, bool):
        g = {a: g for a in layouts.approaches_of(layout)}
    if not isinstance(g, dict) or set(g) - set(layouts.approaches_of(layout)):
        raise SpecError(f"current_plan green_seconds must be a number or a mapping over {list(layouts.approaches_of(layout))}")
    out = []
    for phase in layouts.LAYOUTS[layout]:
        value = g.get(phase[0])
        if value is None:
            raise SpecError(f"current_plan green_seconds is missing {phase[0]}")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 5 <= value <= 180:
            raise SpecError(f"current_plan green for {phase[0]} must be between 5 and 180 seconds")
        out.append(float(value))
    return out


def demand_summary(periods: list, layout: str = layouts.DEFAULT_LAYOUT) -> dict:
    """Planning numbers a client can sanity-check: total vehicles, and how loaded the junction is.

    `load` is the critical flow ratio: the heavier road of each axis over the saturation flow, summed
    across the two axes with the pairs layout, or all four roads summed when each road has its own green
    (each needs its share of the green). Below about 0.85 a good signal plan copes;
    from 0.9 the junction is close to capacity; above 1 it cannot clear the demand whatever the controller does."""
    hours = sum(m for m, _ in periods) / 60.0
    total = sum(sum(r.values()) * m / 60.0 for m, r in periods)
    worst = 0.0
    for _, r in periods:
        # the heaviest road of each phase needs its green: add them up (all roads together when each has its own green)
        load = sum(max(r[a] for a in phase) for phase in layouts.LAYOUTS[layout]) / SATURATION_FLOW
        worst = max(worst, load)
    return {"minutes": hours * 60.0, "vehicles": total, "peak_load": worst}


def advisories(summary: dict, periods: list) -> list:
    notes = []
    load = summary["peak_load"]
    if load > 1.0:
        notes.append(f"Demand exceeds what one lane per road can discharge ({load * 100:.0f}% of capacity, over 100%). Queues will grow "
                     "under any controller; expect little difference between controllers.")
    elif load > 0.9:
        notes.append(f"The junction is close to capacity ({load * 100:.0f}% of what one lane per road can discharge). Gains from a smarter signal are "
                     "limited and results are sensitive to the traffic's randomness.")
    elif load < 0.15:
        notes.append(f"Traffic is very light ({load * 100:.0f}% of what one lane per road can discharge). Almost any controller will keep vehicles moving.")
    if summary["minutes"] > 60:
        notes.append("The demand is longer than 60 minutes; the evaluation episode length in the config "
                     "(episode_length) must cover it or the tail of the demand is never simulated.")
    return notes


def preview(spec: dict) -> dict:
    """Validate `spec` and return {"summary", "advisories"} without writing any files (for live feedback while
    a client edits the numbers). Raises SpecError exactly as build_scenario does."""
    layout = _layout(spec)
    periods = _periods({"name": "preview", **spec}, layouts.approaches_of(layout))
    _mix(spec), _turns(spec)
    _current_plan(spec, layout)
    summary = demand_summary(periods, layout)
    return {"summary": summary, "advisories": advisories(summary, periods)}


def build_scenario(spec: dict, out_dir: str) -> dict:
    """Validate `spec`, write <name>.rou.xml and <name>.yaml into `out_dir`, return a summary:
    {"name", "scenario_yaml", "route_file", "summary", "advisories"}."""
    name = check_name(spec.get("name"))
    unknown = set(spec) - {"name", "description", "duration_minutes", "vehicle_mix", "turns", "demand", "phases", "current_plan", "junction"}
    if unknown:
        raise SpecError(f"unknown top-level keys {sorted(unknown)}")
    layout = _layout(spec)
    junction = layouts.junction_of(layout)
    moves = layouts.JUNCTIONS[junction]["movements"]
    periods, mix, (left, right) = _periods(spec, layouts.approaches_of(layout)), _mix(spec), _turns(spec)
    fixed_plan = _current_plan(spec, layout)

    if len(mix) == 1:
        (vtype,) = mix
        types = f'    <vType id="{vtype}" {VTYPES[vtype]}/>'
    else:
        vtype = "mix"
        lines = ['    <vTypeDistribution id="mix">']
        lines += [f'        <vType id="{k}" probability="{p:.6f}" {VTYPES[k]}/>' for k, p in mix.items()]
        lines.append("    </vTypeDistribution>")
        types = "\n".join(lines)

    routes = [f'    <route id="{m["straight"][0]}" edges="{m["straight"][1]}"/>' for m in moves.values() if "straight" in m]
    for a, m in moves.items():
        rid = m["straight"][0] if "straight" in m else a
        for side in ("left", "right"):
            # a road with a straight movement turns by the `turns` shares; a side road (no straight) uses both of its turns
            share = left if side == "left" else right
            if side in m and ("straight" not in m or share > 0):
                routes.append(f'    <route id="{rid}_{side}" edges="{m[side]}"/>')

    flows, begin = [], 0.0
    for k, (minutes, rates) in enumerate(periods):
        end = begin + minutes * 60.0
        for a, m in moves.items():
            if rates[a] <= 0:
                continue
            if "straight" in m:
                rid = m["straight"][0]
                parts = [(rid, rates[a] * (1.0 - left - right))]
                if left and "left" in m:
                    parts.append((f"{rid}_left", rates[a] * left))
                if right and "right" in m:
                    parts.append((f"{rid}_right", rates[a] * right))
                parts[0] = (rid, rates[a] - sum(r for _, r in parts[1:]))       # a missing turn stays straight
            else:                                                              # the side road of a T: half each way
                parts = [(f"{a}_{side}", rates[a] / 2.0) for side in ("left", "right")]
            flows += [f'    <flow id="flow_{route}_{k}" type="{vtype}" route="{route}" begin="{begin:g}" '
                      f'end="{end:g}" vehsPerHour="{r:g}"/>' for route, r in parts]
        begin = end

    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">\n'
           + types + "\n" + "\n".join(routes) + "\n" + "\n".join(flows) + "\n</routes>\n")

    summary = demand_summary(periods, layout)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    route_path, yaml_path = out / f"{name}.rou.xml", out / f"{name}.yaml"
    route_path.write_text(xml)
    description = spec.get("description") or (
        f"{summary['vehicles']:.0f} vehicles over {summary['minutes']:.0f} minutes (generated by traffic-drl intake)")
    yaml_path.write_text(yaml.safe_dump({"name": name, "description": description, "route_file": route_path.name},
                                        sort_keys=False))
    config_path = None
    plan = layouts.phase_plan(layout)
    if plan or junction != "four_way":        # a layout other than the original needs its own environment config
        cfg_dir = Path(__file__).resolve().parent.parent / "configs"
        config = {"extends": os.path.relpath(cfg_dir / "dqn_v_dqfd.yaml", out.resolve()), "phase_plan": plan or layouts.LAYOUTS[layout]}
        if junction != "four_way":                 # another junction shape: its own network and roads
            config["sumocfg_file"] = os.path.relpath(cfg_dir / layouts.JUNCTIONS[junction]["sumocfg"], out.resolve())
            config["approaches"] = layouts.approach_edges(layout)
        config_path = out / f"{name}.junction.yaml"
        config_path.write_text(yaml.safe_dump(config, sort_keys=False))
    greens = fixed_plan or [40.0] * len(layouts.LAYOUTS[layout])
    return {"name": name, "scenario_yaml": str(yaml_path), "route_file": str(route_path),
            "summary": summary, "advisories": advisories(summary, periods),
            "layout": layout, "junction": junction, "config_yaml": str(config_path) if config_path else None,
            "fixed_plan": greens, "fixed_plan_given": fixed_plan is not None,
            "context": {"name": name, "layout": layout, "current_plan_green_seconds": fixed_plan, "description": description, "periods": [{"minutes": m, **r} for m, r in periods],
                        "vehicle_mix": mix, "turns": {"left": left, "right": right}, "summary": summary}}


def build_from_file(spec_path: str, out_dir: str = None) -> dict:
    spec = load_spec(spec_path)
    return build_scenario(spec, out_dir or os.path.join("projects", str(spec.get("name", "junction"))))


MAX_PERIODS = 8


MAX_PERIOD_HOURS = 16


def _clock(text: str):
    """Minutes since midnight for "07:00" (24:00 allowed as an end time); None when it is not a real time of day."""
    h, m = (int(x) for x in str(text).strip().split(":"))
    if not (0 <= m <= 59 and 0 <= h <= 24 and (h < 24 or m == 0)):
        return None
    return h * 60 + m


def _hours(text) -> float:
    """Length in hours of a period written like "07:00-10:00" (a period may wrap past midnight, like 22:00-06:00).
    None when it cannot be read: not two real times of day, the same time twice, or longer than MAX_PERIOD_HOURS
    (except 00:00-24:00, the whole day)."""
    try:
        start, end = str(text).split("-")
        a, b = _clock(start), _clock(end)
    except (ValueError, TypeError):
        return None
    if a is None or b is None or a == b:
        return None
    span = (b - a) % (24 * 60)
    if a == 0 and b == 24 * 60:
        span = 24 * 60
    return span / 60.0 if span <= MAX_PERIOD_HOURS * 60 or span == 24 * 60 else None


def build_day(spec: dict, out_dir: str) -> dict:
    """A day described as time periods (night, morning peak, ...), each with its own counts per road, built as one
    30-minute scenario per period so the advisor can recommend a timing for each.

        name: kt_day
        vehicle_mix: mixed
        phases: one_road_at_a_time
        current_plan: {green_seconds: 40}
        day:
          - {label: Night, hours: "22:00-06:00", demand: {east: 60, north: 80, west: 60, south: 80}}
          - {label: Morning peak, hours: "07:00-10:00", demand: {east: 300, north: 400, west: 300, south: 400}}

    `hours` is optional; it weights the periods in the day-level summary (equal weights without it).
    Returns {"name", "layout", "config_yaml", "fixed_plan", "fixed_plan_given", "periods": [...], "context"}; every
    period has its own scenario_yaml, rates, summary and advisories."""
    name = check_name(spec.get("name"))
    unknown = set(spec) - {"name", "description", "vehicle_mix", "turns", "day", "phases", "current_plan", "junction"}
    if unknown:
        raise SpecError(f"unknown top-level keys {sorted(unknown)}")
    day = spec.get("day")
    if not isinstance(day, list) or not 2 <= len(day) <= MAX_PERIODS:
        raise SpecError(f"`day` must list between 2 and {MAX_PERIODS} periods")
    periods, config_yaml, fixed_plan, fixed_given, layout = [], None, None, False, layouts.DEFAULT_LAYOUT
    for i, entry in enumerate(day):
        if not isinstance(entry, dict) or "demand" not in entry or set(entry) - {"label", "hours", "demand"}:
            raise SpecError(f"day period {i + 1} must be {{label, hours, demand}}")
        sub = {"name": f"{name}_p{i + 1}", "demand": entry["demand"], "duration_minutes": 30}
        for key in ("vehicle_mix", "turns", "phases", "current_plan", "junction"):
            if key in spec:
                sub[key] = spec[key]
        built = build_scenario(sub, Path(out_dir) / f"p{i + 1}")
        layout, config_yaml, fixed_plan, fixed_given = built["layout"], built["config_yaml"], built["fixed_plan"], built["fixed_plan_given"]
        hours = _hours(entry.get("hours")) if entry.get("hours") else None
        if entry.get("hours") and hours is None:
            raise SpecError(f"day period {i + 1} ({entry.get('label') or 'no name'}): the hours \"{entry['hours']}\" are not usable. "
                            f"Write two times of the day like 07:00-10:00 (up to {MAX_PERIOD_HOURS} hours long, or 22:00-06:00 across midnight)")
        periods.append({"label": str(entry.get("label") or f"Period {i + 1}"), "hours": entry.get("hours"),
                        "weight_hours": hours, "scenario_yaml": built["scenario_yaml"],
                        "rates": {a: float(entry["demand"].get(a, 0) or 0) for a in layouts.approaches_of(built["layout"])},
                        "summary": built["summary"], "advisories": built["advisories"]})
    if any(p["weight_hours"] is None for p in periods):
        for p in periods:
            p["weight_hours"] = None
    return {"name": name, "layout": layout, "junction": layouts.junction_of(layout), "config_yaml": config_yaml, "fixed_plan": fixed_plan,
            "fixed_plan_given": fixed_given, "periods": periods,
            "context": {"name": name, "layout": layout, "current_plan_green_seconds": fixed_plan if fixed_given else None,
                        "vehicle_mix": _mix(spec), "turns": dict(zip(("left", "right"), _turns(spec)))}}

