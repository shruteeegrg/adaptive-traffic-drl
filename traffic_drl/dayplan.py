"""A timing recommendation for every period of the day, in the style of Google's Green Light: look at how the traffic
changes through the day and suggest, per period, a change an engineer can apply and then check.

For each period (night, morning peak, midday, ...), on that period's own counts:

  1. Candidate fixed plans are built the way a traffic engineer retimes a signal: the cycle length is chosen from a
     few options and the green is split between the phases in proportion to each phase's traffic (Webster style).
     They are scored on selection seeds (20000+); the best one, if it beats the current plan there, is the
     "retimed" plan. A fixed plan needs no detectors, so it can be programmed as a time-of-day schedule.
  2. The current plan, the retimed plan and the density rule are compared on fresh test seeds (30000+).
  3. Two recommendations: WITHOUT detectors (keep the current plan or use the retimed fixed plan) and WITH detectors
     (the density rule, only if it clearly beats the best fixed option).

Periods are independent simulations of 30 minutes each, so they run in parallel processes. Everything that decides is
a pure function (`webster_plan`, `candidate_plans`, `recommend_period`, `day_summary`) so it can be tested without SUMO.
"""

import datetime
import json
import os
from concurrent.futures import ProcessPoolExecutor

from traffic_drl import compare, layouts, rule_tuning, stats

CYCLES = (60, 90, 120, 160)               # candidate cycle lengths in seconds
TUNE_SEED, EVAL_SEED = 20000, 30000       # selection seeds for choosing the retimed plan, test seeds for judging it
MAX_GREEN = 180.0
PEDESTRIAN_GREEN = 15.0                   # default floor for every green: a 7 m crossing needs about 13 s to cross
FIRM_EPISODES, MIN_EPISODES = 100, 30


def webster_plan(rates: dict, layout: str, cycle: float, yellow: float = layouts.YELLOW_SECONDS, min_green: float = PEDESTRIAN_GREEN):
    """Green seconds per phase for a cycle length, split in proportion to each phase's critical traffic (the heavier
    road of a phase), no phase below `min_green`. None if the cycle is too short to give every phase `min_green`."""
    phases = layouts.LAYOUTS[layout]
    flows = [max(rates[a] for a in group) for group in phases]
    usable = cycle - yellow * len(phases)
    if usable < min_green * len(phases) - 1e-9:
        return None
    greens, floored = {}, set()
    while True:                                   # proportional split; phases that fall below the floor are held at it
        free = [i for i in range(len(flows)) if i not in floored]
        left = usable - min_green * len(floored)
        total = sum(flows[i] for i in free) or 1.0
        share = {i: (left * flows[i] / total if sum(flows[i] for i in free) else left / len(free)) for i in free}
        low = [i for i in free if share[i] < min_green]
        if not low:
            greens = {**{i: min_green for i in floored}, **share}
            break
        floored.update(low)
    return [float(min(MAX_GREEN, max(min_green, round(greens[i])))) for i in range(len(flows))]


def candidate_plans(rates: dict, layout: str, current: list, min_green: float = PEDESTRIAN_GREEN) -> list:
    """[(label, greens)]: the proportional plan for each cycle length that fits `min_green`, without duplicates of each
    other or of `current`."""
    seen, out = {tuple(current)}, []
    for cycle in CYCLES:
        greens = webster_plan(rates, layout, cycle, min_green=min_green)
        if greens is not None and tuple(greens) not in seen:
            seen.add(tuple(greens))
            out.append((f"cycle{cycle}", greens))
    return out


def fixed_arg(greens) -> str:
    return "/".join(f"{g:g}" for g in greens)


def _verdict(candidate: list, reference: list) -> str:
    p = stats.welch_t_test(candidate, reference)["p"]
    return compare.verdict(stats.mean(reference), stats.mean(candidate), p, 0.05, compare.MIN_ABS[compare.PRIMARY])


def _pct(new: float, old: float) -> float:
    return 100.0 * (new - old) / old if old else 0.0


def recommend_period(values: dict) -> dict:
    """`values` maps 'current', 'rule' and optionally 'retimed' to the per-run mean waiting (same traffic for all).
    Returns what to do without detectors and with detectors, each with the change against the current plan."""
    cur = values["current"]
    ev = {"current": {"mean": stats.mean(cur), "verdict": "reference"}}
    for label in ("retimed", "rule"):
        if label in values:
            ev[label] = {"mean": stats.mean(values[label]), "verdict": _verdict(values[label], cur),
                         "change_pct": _pct(stats.mean(values[label]), stats.mean(cur))}
    no_det = "retimed" if "retimed" in values and ev["retimed"]["verdict"] == "better" else "current"
    with_det = no_det
    if "rule" in values:
        ref = values[no_det]
        if _verdict(values["rule"], ref) == "better":
            with_det = "rule"
    out = {"evidence": ev}
    for key, choice in (("without_detectors", no_det), ("with_detectors", with_det)):
        out[key] = {"choice": choice, "mean": ev[choice]["mean"],
                    "change_pct": 0.0 if choice == "current" else ev[choice]["change_pct"]}
    return out


def day_summary(periods: list) -> dict:
    """Average vehicles waiting over the day (weighted by hours when every period has them, else equally), under the
    current plan, the recommended fixed plans and the density rule."""
    if all(p.get("weight_hours") for p in periods):
        weights = [p["weight_hours"] for p in periods]
    else:
        weights = [1.0] * len(periods)
    total = sum(weights)

    def avg(f):
        return sum(w * f(p) for w, p in zip(weights, periods)) / total

    cur = avg(lambda p: p["evidence"]["current"]["mean"])
    no_det = avg(lambda p: p["without_detectors"]["mean"])
    with_det = avg(lambda p: p["with_detectors"]["mean"])
    return {"weighted_by_hours": all(p.get("weight_hours") for p in periods), "current": cur,
            "without_detectors": no_det, "with_detectors": with_det,
            "change_without_detectors_pct": _pct(no_det, cur), "change_with_detectors_pct": _pct(with_det, cur)}


def _run_period(job: dict) -> dict:
    """One period in its own process: choose the retimed plan on selection seeds, then judge it on test seeds."""
    out = job["out_dir"]
    cur_arg = fixed_arg(job["current"])
    controllers = [f"current=fixed:{cur_arg}"] + [f"{label}=fixed:{fixed_arg(g)}" for label, g in job["candidates"]]
    tune_summary, _ = compare.run_comparison(job["config"], [job["scenario_yaml"]], controllers, episodes=job["tune_episodes"],
                                             seed_base=TUNE_SEED, out_dir=os.path.join(out, "tuning"), reference="current",
                                             log=lambda *_: None)
    means = {r["controller"]: r["mean"] for r in tune_summary}
    tuning = [{"plan": label, "green_seconds": g, "mean_waiting": means[label]} for label, g in job["candidates"]]
    best = min(job["candidates"], key=lambda c: means[c[0]], default=None)
    retimed = best if best and means[best[0]] < means["current"] else None

    rule, tuned = job["rule"], None
    if job.get("tune_rule"):
        tuned = rule_tuning.tune_rule(job["config"], job["scenario_yaml"], job["rule_settings"], os.path.join(out, "rule_tuning"),
                                      search_episodes=job["tune_episodes"], confirm_episodes=max(10, job["tune_episodes"] * 2))
        rule = rule_tuning.rule_arg(tuned["rule"])

    controllers = [f"current=fixed:{cur_arg}"]
    if retimed:
        controllers.append(f"retimed=fixed:{fixed_arg(retimed[1])}")
    controllers.append(f"rule={rule}")
    rows = []
    summary, _ = compare.run_comparison(job["config"], [job["scenario_yaml"]], controllers, episodes=job["episodes"],
                                        seed_base=EVAL_SEED, out_dir=os.path.join(out, "evaluation"), reference="current",
                                        log=lambda *_: None, episode_rows_out=rows)
    values = {c: [r[compare.PRIMARY] for r in rows if r["controller"] == c] for c in {r["controller"] for r in rows}}
    ci = {r["controller"]: r["ci95"] for r in summary}
    return {"tuning": tuning, "retimed": {"label": retimed[0], "green_seconds": retimed[1]} if retimed else None,
            "values": values, "ci95": ci, "rule_tuning": tuned}


def effective_rule(layout: str, min_green: float = PEDESTRIAN_GREEN) -> dict:
    """The density rule as it is actually simulated and reported: the layout's default settings, with the pedestrian floor
    applied to the minimum (and the maximum, so it is never below the minimum)."""
    r = dict(layouts.DEFAULT_RULES[layout])
    r["min"] = max(r["min"], min_green)
    r["max"] = max(r["max"], min_green)
    return r


def period_jobs(built: dict, out_dir: str, config: str, episodes: int, tune_episodes: int, min_green: float = PEDESTRIAN_GREEN,
                tune_rule: bool = False) -> list:
    """One job per period (run by `_run_period`, possibly in a pool shared with other days)."""
    if episodes < 2 or tune_episodes < 2:
        raise ValueError("episodes and tune_episodes must each be at least 2 (the comparison needs two runs to judge a difference)")
    layout, current = built["layout"], built["fixed_plan"]
    r = effective_rule(layout, min_green)
    rule_spec = f"actuated:min={r['min']:g},max={r['max']:g},ratio={r['ratio']},gap={r['gap']}"
    jobs = []
    for i, p in enumerate(built["periods"], start=1):
        jobs.append({"config": config, "scenario_yaml": p["scenario_yaml"], "current": current, "rule": rule_spec, "rule_settings": r, "tune_rule": tune_rule,
                     "candidates": candidate_plans(p["rates"], layout, current, min_green), "episodes": episodes,
                     "tune_episodes": tune_episodes, "out_dir": os.path.join(out_dir, f"period{i}")})
        os.makedirs(jobs[-1]["out_dir"], exist_ok=True)
    return jobs


def assemble(built: dict, results: list, out_dir: str, episodes: int, tune_episodes: int, min_green: float = PEDESTRIAN_GREEN,
             meta: dict = None) -> dict:
    """Turn the per-period results of `_run_period` into the day's advice and write out_dir/day_advice.json."""
    layout, current = built["layout"], built["fixed_plan"]
    periods = []
    for p, res in zip(built["periods"], results):
        rec = recommend_period(res["values"])
        for label, info in rec["evidence"].items():
            info["ci95"] = res["ci95"].get(label)
        current_info = {"green_seconds": current, **layouts.cycle_summary(current)}
        retimed = res["retimed"]
        if retimed:
            retimed = {**retimed, **layouts.cycle_summary(retimed["green_seconds"])}
        periods.append({"label": p["label"], "hours": p["hours"], "weight_hours": p["weight_hours"], "rates": p["rates"],
                        "load": p["summary"]["peak_load"], "advisories": p["advisories"], "current": current_info,
                        "retimed": retimed, "tuning": res["tuning"], **rec,
                        **({"rule_settings": res["rule_tuning"]["rule"], "rule_tuned": res["rule_tuning"]["tuned"],
                            "rule_tuning": {k: res["rule_tuning"][k] for k in ("tried", "steps", "confirm")}} if res.get("rule_tuning") else {})})
    n = episodes
    confidence = "firm" if n >= FIRM_EPISODES else "moderate" if n >= MIN_EPISODES else "preliminary"
    summary = day_summary(periods)
    advice = {"name": built["name"], "layout": layout, "given_by_client": built["fixed_plan_given"], "episodes": n,
              "tune_episodes": tune_episodes, "min_green": min_green, "tune_rule": any(r.get("rule_tuning") for r in results), "confidence": confidence, "rule": effective_rule(layout, min_green),
              "periods": periods, "summary": summary, "context": built["context"],
              "meta": {"created": datetime.date.today().isoformat(), **{k: str(v).strip()[:80] for k, v in (meta or {}).items() if str(v).strip()}},
              "headline": headline(periods, summary, confidence, n)}
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "day_advice.json"), "w") as f:
        json.dump(advice, f, indent=2)
    return advice


def advise_day(built: dict, out_dir: str, config: str, episodes: int = 30, tune_episodes: int = 5, workers: int = None,
               log=print, min_green: float = PEDESTRIAN_GREEN, meta: dict = None, tune_rule: bool = False) -> dict:
    """Recommend a timing for each period of a day built by `intake.build_day`. Writes out_dir/day_advice.json."""
    jobs = period_jobs(built, out_dir, config, episodes, tune_episodes, min_green, tune_rule)
    workers = workers or min(len(jobs), max(1, (os.cpu_count() or 2) - 1), 6)
    log(f"day plan: {len(jobs)} periods, {workers} at a time")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(_run_period, jobs))
    return assemble(built, results, out_dir, episodes, tune_episodes, min_green, meta)


def headline(periods: list, summary: dict, confidence: str, episodes: int) -> str:
    changed = sum(1 for p in periods if p["without_detectors"]["choice"] != "current")
    base = f"{confidence}, {episodes} simulated runs per option"
    parts = [f"Re-time {changed} of {len(periods)} periods" if changed else "Keep the current plan in every period"]
    if changed:
        parts.append(f"{abs(summary['change_without_detectors_pct']):.0f}% fewer vehicles waiting across the day without detectors")
    if summary["change_with_detectors_pct"] < summary["change_without_detectors_pct"] - 5:
        parts.append(f"{abs(summary['change_with_detectors_pct']):.0f}% with vehicle detectors")
    return "; ".join(parts) + f" ({base})."
