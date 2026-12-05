#!/usr/bin/env python3
"""Exam for the impact report, using the fresh-seed runs of the day-plan exam as stand-in "counts at the junction".

    python scripts/eval_impact.py --exam results/comparisons/day_plan_test_ped15 --out-dir results/comparisons/impact_report_test

For each period where the day plan recommended a change, the current plan's episodes on seeds 50000+ are the "before"
counts and the recommended option's episodes on DIFFERENT seeds are the "after" counts (so before and after are
independent samples, as in real life). `impact.assess_period` judges them against the day plan's own prediction.
Three situations are checked:
  applied      the recommended option really was applied: should be judged "matches" (or "less_than_predicted")
  nothing      nothing was changed (after = more current-plan episodes): should NOT be judged better ("no_change")
  bad          the change made things worse (before and after swapped): should be judged "worse"
`--counts` sets how many counts there are before and after (real counts are fewer than simulated episodes).
"""
import argparse
import csv
import glob
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from traffic_drl import compare, impact  # noqa: E402


def load(path):
    out = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            out.setdefault(r["controller"], []).append(float(r[compare.PRIMARY]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--exam", required=True, help="a day-plan exam folder (day*/day_advice.json, day*/period*/fresh/)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--counts", type=int, nargs="+", default=[5, 10])
    ap.add_argument("--noise", type=float, default=0.0,
                    help="multiply every count by exp(N(0, noise)) to mimic miscounting and day-to-day variation (0.4 = about 40%% spread)")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    jitter = lambda xs: [x * math.exp(rng.gauss(0, args.noise)) if args.noise else x for x in xs]   # noqa: E731
    rows = []
    for adv_path in sorted(glob.glob(os.path.join(args.exam, "day*", "day_advice.json"))):
        day = os.path.dirname(adv_path)
        advice = json.load(open(adv_path))
        for j, period in enumerate(advice["periods"], start=1):
            eps = load(os.path.join(day, f"period{j}", "fresh", "compare_episodes.csv"))
            for applied, key in (("without_detectors", "no_det"), ("with_detectors", "with_det")):
                if period[applied]["choice"] == "current" or key not in eps or "current" not in eps:
                    continue
                for n in args.counts:
                    cur, new = eps["current"], eps[key]
                    case = {"applied": (cur[:n], new[n:2 * n]), "nothing": (cur[:n], cur[n:2 * n]), "bad": (new[:n], cur[n:2 * n])}
                    for name, (before, after) in case.items():
                        if len(before) < n or len(after) < n:
                            continue
                        r = impact.assess_period(period, {"label": period["label"], "applied": applied, "before": jitter(before), "after": jitter(after)})
                        rows.append({"day": os.path.basename(day), "period": period["label"], "option": applied, "counts": n,
                                     "case": name, "outcome": r["outcome"], "predicted": r["predicted_change_pct"],
                                     "observed": r.get("observed_change_pct")})
    summary = {}
    for n in args.counts:
        for case in ("applied", "nothing", "bad"):
            sel = [r["outcome"] for r in rows if r["counts"] == n and r["case"] == case]
            summary[f"counts={n} case={case}"] = {"cases": len(sel), **{o: sel.count(o) for o in sorted(set(sel))}}
    os.makedirs(args.out_dir, exist_ok=True)
    json.dump({"noise": args.noise, "summary": summary, "rows": rows}, open(os.path.join(args.out_dir, "summary.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
