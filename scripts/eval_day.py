#!/usr/bin/env python3
"""Exam for the day plan: do its recommendations hold up on traffic it has not seen?

    python scripts/eval_day.py --days 12 --episodes 20 --out-dir results/comparisons/day_plan_test

Random days (4 periods each, one-road-at-a-time junction, current plan 40 s per road, mixed vehicles) are drawn from a
fixed seed. For each day `advise_day` makes its recommendations (retimed plan chosen on seeds 20000+, options judged on
seeds 30000+). Then the options it recommended are run again against the current plan on FRESH seeds (50000+), which
play no part in any choice. The claims are the numbers from the advisor; the check is the fresh-seed numbers.
"""
import argparse
import json
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from traffic_drl import compare, dayplan, intake, layouts, stats  # noqa: E402

FRESH_SEED = 50000
HOURS = [("00:00-06:00", "Night"), ("06:00-10:00", "Morning"), ("10:00-16:00", "Midday"), ("16:00-22:00", "Evening")]


def random_day(rng: random.Random, i: int) -> dict:
    periods = []
    for hours, label in HOURS:
        main = rng.uniform(30, 480)                   # veh/h on the busier road (one road at a time carries about half the volume)
        ratio = rng.uniform(0.3, 1.0)
        east_heavy = rng.random() < 0.5
        a, b = (main, main * ratio) if east_heavy else (main * ratio, main)
        periods.append({"label": label, "hours": hours, "demand": {"east": round(a), "west": round(a * rng.uniform(.8, 1.2)),
                                                                   "north": round(b), "south": round(b * rng.uniform(.8, 1.2))}})
    return {"name": f"day{i:02d}", "vehicle_mix": "mixed", "turns": {"left": 0.1, "right": 0.1},
            "phases": "one_road_at_a_time", "current_plan": {"green_seconds": 40}, "day": periods}


def _fresh(job: dict) -> dict:
    """Run the recommended options and the current plan on fresh seeds; {label: [per-run waiting]}. Identical options share a run."""
    distinct = {}
    for label, spec in job["ctl"].items():
        distinct.setdefault(spec, label)
    runs = []
    compare.run_comparison(job["config"], [job["scenario_yaml"]], [f"{label}={spec}" for spec, label in distinct.items()],
                           episodes=job["episodes"], seed_base=FRESH_SEED, out_dir=job["out"], reference="current",
                           log=lambda *_: None, episode_rows_out=runs)
    by = {label: [x[compare.PRIMARY] for x in runs if x["controller"] == label] for label in distinct.values()}
    return {label: by[distinct[spec]] for label, spec in job["ctl"].items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--days", type=int, default=12)
    ap.add_argument("--episodes", type=int, default=20)
    ap.add_argument("--tune", type=int, default=5, help="selection runs per candidate plan")
    ap.add_argument("--min-green", type=float, default=dayplan.PEDESTRIAN_GREEN, help="shortest green allowed (seconds)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    r = layouts.DEFAULT_RULES["one_road_at_a_time"]
    rule = f"actuated:min={max(r['min'], args.min_green):g},max={max(r['max'], args.min_green):g},ratio={r['ratio']},gap={r['gap']}"
    workers = max(1, (os.cpu_count() or 2) - 1)
    days, all_jobs = [], []
    for i in range(args.days):                       # every period of every day goes into one pool, so all cores stay busy
        spec = random_day(rng, i)
        out = os.path.join(args.out_dir, spec["name"])
        built = intake.build_day(spec, os.path.join(out, "scenarios"))
        jobs = dayplan.period_jobs(built, out, built["config_yaml"], args.episodes, args.tune, args.min_green)
        days.append((spec, out, built, len(jobs)))
        all_jobs += jobs
    with ProcessPoolExecutor(max_workers=workers) as pool:
        period_results = list(pool.map(dayplan._run_period, all_jobs))
    print(f"advised {len(all_jobs)} periods", flush=True)
    jobs, claims, k = [], [], 0
    for spec, out, built, n in days:
        advice = dayplan.assemble(built, period_results[k:k + n], out, args.episodes, args.tune, args.min_green)
        k += n
        cur = built["fixed_plan"]
        for j, (p, built_p) in enumerate(zip(advice["periods"], built["periods"]), start=1):
            def arg(choice):
                return {"current": f"fixed:{dayplan.fixed_arg(cur)}", "rule": rule,
                        "retimed": f"fixed:{dayplan.fixed_arg(p['retimed']['green_seconds'])}" if p["retimed"] else None}[choice]
            nd, wd = p["without_detectors"]["choice"], p["with_detectors"]["choice"]
            ctl = {"current": arg("current"), "no_det": arg(nd), "with_det": arg(wd)}
            jobs.append({"config": built["config_yaml"], "scenario_yaml": built_p["scenario_yaml"], "ctl": ctl, "episodes": args.episodes,
                         "out": os.path.join(out, f"period{j}", "fresh")})
            claims.append({"day": spec["name"], "period": p["label"], "rates": built_p["rates"], "load": p["load"], "no_det": nd,
                           "with_det": wd, "claimed": {"no_det": p["without_detectors"]["change_pct"],
                                                       "with_det": p["with_detectors"]["change_pct"]}, "ctl": ctl})
    with ProcessPoolExecutor(max_workers=workers) as pool:
        fresh = list(pool.map(_fresh, jobs))

    rows = []
    for row, vals in zip(claims, fresh):
        ctl = row.pop("ctl")
        row["fresh_mean"] = {k: stats.mean(v) for k, v in vals.items()}
        for k in ("no_det", "with_det"):
            row[f"fresh_{k}"] = "same" if ctl[k] == ctl["current"] else dayplan._verdict(vals[k], vals["current"])
            row[f"fresh_{k}_pct"] = 0.0 if ctl[k] == ctl["current"] else dayplan._pct(row["fresh_mean"][k], row["fresh_mean"]["current"])
        rows.append(row)

    def tally(key):
        v = [r[key] for r in rows]
        return {x: v.count(x) for x in ("better", "tie", "small", "worse", "same")}

    def gmean(key):
        return math.exp(sum(math.log((r["fresh_mean"][key] + 1) / (r["fresh_mean"]["current"] + 1)) for r in rows) / len(rows)) - 1

    summary = {"days": args.days, "episodes": args.episodes, "periods": len(rows),
               "choices_no_det": {c: sum(r["no_det"] == c for r in rows) for c in ("current", "retimed")},
               "choices_with_det": {c: sum(r["with_det"] == c for r in rows) for c in ("current", "retimed", "rule")},
               "fresh_no_det": tally("fresh_no_det"), "fresh_with_det": tally("fresh_with_det"),
               "gmean_fresh_no_det": gmean("no_det"), "gmean_fresh_with_det": gmean("with_det"),
               "mean_claimed_no_det": stats.mean([r["claimed"]["no_det"] for r in rows]),
               "mean_fresh_no_det_pct": stats.mean([r["fresh_no_det_pct"] for r in rows]),
               "mean_claimed_with_det": stats.mean([r["claimed"]["with_det"] for r in rows]),
               "mean_fresh_with_det_pct": stats.mean([r["fresh_with_det_pct"] for r in rows])}
    with open(os.path.join(args.out_dir, "summary.json"), "w") as f:
        json.dump({"summary": summary, "periods": rows}, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
