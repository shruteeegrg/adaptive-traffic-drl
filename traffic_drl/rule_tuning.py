"""Tune the density rule's settings for one junction's own traffic.

The rule has four settings: the shortest green (`min`, held at the pedestrian floor and never tuned below it), the longest
green (`max`), how many times more vehicles another road must hold before the green is cut short (`ratio`), and how few
vehicles count as "the road has emptied" (`gap`). The defaults suit an average junction; a junction with one very heavy road
or very light traffic may want others.

How it is done (and why the answer can be trusted):

  1. SEARCH on selection seeds: one setting at a time (a coordinate search), keep a candidate value only if it lowers the
     average waiting by at least `MIN_GAIN` against the best settings found so far.
  2. CONFIRM on a separate block of seeds: the tuned settings are used only if they clearly beat the defaults there (the
     usual rule: p < 0.05, at least 5% and at least 2 vehicles). Otherwise the defaults stay, and the report says so.
  3. The day plan then judges the rule on the fresh test seeds, so the tuned settings never see the seeds that decide the
     verdict.

`search` and `tune_rule` take the comparison function as a parameter so the logic is tested without SUMO.
"""

import os

from traffic_drl import compare

SEARCH_SEED, CONFIRM_SEED = 20000, 25000          # the day plan's test seeds start at 30000
MIN_GAIN = 0.03                                    # a value must cut the waiting by 3% on the search seeds to be adopted
GRID = {"ratio": (1.0, 1.5, 2.0, 3.0, 4.0, 6.0), "max": (30.0, 40.0, 60.0, 90.0), "gap": (0.0, 1.0, 2.0, 3.0)}
ORDER = ("ratio", "max", "gap")


def rule_arg(rule: dict) -> str:
    return f"actuated:min={rule['min']:g},max={rule['max']:g},ratio={rule['ratio']:g},gap={rule['gap']:g}"


def candidates(rule: dict, key: str) -> list:
    """Rules that differ from `rule` in one setting (a longest green is never shorter than the shortest green)."""
    out = []
    for v in GRID[key]:
        if v == rule[key] or (key == "max" and v < rule["min"]):
            continue
        out.append({**rule, key: v})
    return out


def search(start: dict, run, passes: int = 1, min_gain: float = MIN_GAIN):
    """Coordinate search. `run(rules)` -> {label: mean waiting} for a dict of labelled rules on the search seeds.
    Returns (best_rule, number_of_rules_tried, log)."""
    best, tried, log = dict(start), 0, []
    base = None
    for _ in range(passes):
        moved = False
        for key in ORDER:
            cand = candidates(best, key)
            if not cand:
                continue
            labelled = {"base": best, **{f"{key}_{c[key]:g}": c for c in cand}}
            means = run(labelled)
            tried += len(cand)
            base = means["base"]
            pick = min(cand, key=lambda c: means[f"{key}_{c[key]:g}"])
            gain = (base - means[f"{key}_{pick[key]:g}"]) / max(base, 1e-9)
            log.append({"setting": key, "from": best[key], "to": pick[key], "gain_pct": round(100 * gain, 1), "adopted": gain >= min_gain})
            if gain >= min_gain:
                best, moved = pick, True
        if not moved:
            break
    return best, tried, log


def tune_rule(config: str, scenario_yaml: str, start: dict, out_dir: str, search_episodes: int = 5, confirm_episodes: int = 10,
              passes: int = 1, run_comparison=compare.run_comparison) -> dict:
    """Search, then confirm. Returns {"rule": settings to use, "tuned": bool, "default": start, "tried": n, "steps": [...],
    "confirm": {"default_mean", "tuned_mean", "verdict"} or None}."""
    def run(labelled):
        controllers = [f"{label}={rule_arg(r)}" for label, r in labelled.items()]
        summary, _ = run_comparison(config, [scenario_yaml], controllers, episodes=search_episodes, seed_base=SEARCH_SEED,
                                    out_dir=os.path.join(out_dir, "search"), reference="base", log=lambda *_: None)
        return {r["controller"]: r["mean"] for r in summary}

    best, tried, steps = search(start, run, passes)
    out = {"rule": dict(start), "tuned": False, "default": dict(start), "tried": tried, "steps": steps, "confirm": None}
    if best == start:
        return out
    summary, _ = run_comparison(config, [scenario_yaml], [f"default={rule_arg(start)}", f"tuned={rule_arg(best)}"], episodes=confirm_episodes,
                                seed_base=CONFIRM_SEED, out_dir=os.path.join(out_dir, "confirm"), reference="default", log=lambda *_: None)
    rows = {r["controller"]: r for r in summary}
    out["confirm"] = {"default_mean": rows["default"]["mean"], "tuned_mean": rows["tuned"]["mean"], "verdict": rows["tuned"]["verdict"]}
    if rows["tuned"]["verdict"] == "better":
        out["rule"], out["tuned"] = best, True
    return out
