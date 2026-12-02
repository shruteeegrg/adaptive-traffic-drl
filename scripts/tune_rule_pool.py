#!/usr/bin/env python3
"""Re-tune the density rule (and the fixed timer) on the client-style SELECT pool, in parallel.

    python scripts/tune_rule_pool.py --episodes 5 --out-dir results/tuning/rule_mixed

The original rule settings were tuned on cars-only traffic (results/tuning/actuated). This tunes the same rule on the
mixed-fleet, turning, quiet-to-near-capacity select pool (selection seeds 20000+, never the test seeds 30000+), one
`tune_actuated.py` process per scenario, then ranks every setting by the geometric-mean waiting across the pool.
Writes best_settings.json (best rule, best fixed timer, and the old settings scored on the same runs).
"""
import argparse
import csv
import json
import math
import os
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OLD_RULE = "a_min10_max40_r4_g0"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--episodes", type=int, default=5)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--pool", default="configs/scenarios/client_pool/select")
    ap.add_argument("--config", default="configs/dqn_v_dqfd.yaml")
    ap.add_argument("--min-green", default="5,10,15")
    ap.add_argument("--max-green", default="30,40,60")
    ap.add_argument("--ratio", default="1.5,2.5,4,6")
    ap.add_argument("--gap", default="0,1")
    ap.add_argument("--fixed-greens", default="20,30,50,60")
    ap.add_argument("--out-dir", default="results/tuning/rule_mixed")
    args = ap.parse_args()

    scenarios = sorted(p for p in os.listdir(os.path.join(ROOT, args.pool)) if p.endswith(".yaml"))
    running, queue = [], list(scenarios)
    while queue or running:
        running = [p for p in running if p.poll() is None]
        while queue and len(running) < args.workers:
            name = queue.pop(0)
            out = os.path.join(args.out_dir, name[:-5])
            os.makedirs(out, exist_ok=True)
            cmd = [sys.executable, "scripts/tune_actuated.py", "--config", args.config, "--scenarios",
                   os.path.join(args.pool, name), "--episodes", str(args.episodes), "--seed-base", "20000",
                   "--min-green", args.min_green, "--max-green", args.max_green, "--ratio", args.ratio, "--gap", args.gap,
                   "--fixed-greens", args.fixed_greens, "--out-dir", out]
            running.append(subprocess.Popen(cmd, cwd=ROOT, stdout=open(os.path.join(out, "log.txt"), "w"),
                                            stderr=subprocess.STDOUT))
        time.sleep(3)

    by_ctrl = {}
    for name in scenarios:
        with open(os.path.join(ROOT, args.out_dir, name[:-5], "compare_summary.csv")) as f:
            for row in csv.DictReader(f):
                by_ctrl.setdefault(row["controller"], {})[name[:-5]] = float(row["mean"])
    score = lambda d: math.exp(sum(math.log1p(v) for v in d.values()) / len(d)) - 1   # noqa: E731
    ranked = sorted((score(d), c) for c, d in by_ctrl.items() if len(d) == len(scenarios))
    is_rule = lambda c: c.startswith("a_")                                            # noqa: E731
    is_fixed = lambda c: c == "fixed" or c.startswith("f_")                           # noqa: E731

    def spec(c):
        return (f"actuated:min={c.split('_min')[1].split('_')[0]},max={c.split('_max')[1].split('_')[0]},"
                f"ratio={c.split('_r')[-1].split('_')[0]},gap={c.split('_g')[-1]}")

    best_rule = next(c for s, c in ranked if is_rule(c))
    best_fixed = next(c for s, c in ranked if is_fixed(c))
    scores = dict((c, s) for s, c in ranked)
    lines = [f"Select pool ({len(scenarios)} scenarios), {args.episodes} episodes each, seeds 20000+. Geometric-mean waiting (lower is better).", "",
             "| Rank | Controller | Score |", "|---|---|---|"]
    lines += [f"| {i} | {c} | {s:.2f} |" for i, (s, c) in enumerate([r for r in ranked if is_rule(r[1])][:10], 1)]
    lines += ["", f"Best rule: {best_rule} ({scores[best_rule]:.2f}); old rule {OLD_RULE} ({scores[OLD_RULE]:.2f}); "
              f"best fixed timer {best_fixed} ({scores[best_fixed]:.2f}); fixed 40 s ({scores['fixed']:.2f})."]
    result = {"best_rule": best_rule, "best_rule_spec": spec(best_rule), "best_rule_score": scores[best_rule],
              "old_rule": OLD_RULE, "old_rule_spec": spec(OLD_RULE), "old_rule_score": scores[OLD_RULE],
              "best_fixed": best_fixed, "best_fixed_score": scores[best_fixed], "fixed40_score": scores["fixed"],
              "episodes": args.episodes, "scenarios": scenarios,
              "per_scenario": {c: by_ctrl[c] for c in (best_rule, OLD_RULE, best_fixed, "fixed")}}
    with open(os.path.join(ROOT, args.out_dir, "best_settings.json"), "w") as f:
        json.dump(result, f, indent=1)
    with open(os.path.join(ROOT, args.out_dir, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
