#!/usr/bin/env python3
"""The exam for the density rule on a junction that serves one road at a time: the untouched four-phase test pool.

    python scripts/eval_layout.py --episodes 20 --out-dir results/comparisons/rule_4phase_test

Controllers, all on identical traffic (test seeds 30000+):
  plan    the junction's current plan, 40 s of green per road (the baseline everything is compared with)
  best    the best fixed plan found on the select pool (a shorter green per road)
  old     the density rule with its two-phase settings (min 10, max 40, ratio 4, gap 0)
  rule    the density rule re-tuned on the four-phase select pool (results/tuning/rule_4phase)
Settings were fixed on the select pool before this was run. One `traffic-drl compare` process per scenario.
"""
import argparse
import csv
import json
import math
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from traffic_drl import compare, layouts, stats  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CONFIG = "configs/dqn_v_dqfd_4ph.yaml"
LABELS = ("plan", "best", "old", "rule")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--episodes", type=int, default=20)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--pool", default="configs/scenarios/client_pool_4ph/test")
    ap.add_argument("--best-fixed", type=float, default=15.0, help="green seconds of the best fixed plan (from the tuning)")
    args = ap.parse_args()

    r = layouts.DEFAULT_RULES["one_road_at_a_time"]
    controllers = ["--controller", "plan=fixed:40", "--controller", f"best=fixed:{args.best_fixed:g}",
                   "--controller", "old=actuated:min=10,max=40,ratio=4,gap=0",
                   "--controller", f"rule=actuated:min={r['min']},max={r['max']},ratio={r['ratio']},gap={r['gap']}"]
    scenarios = sorted(p for p in os.listdir(os.path.join(ROOT, args.pool)) if p.endswith(".yaml"))
    running, queue = [], list(scenarios)
    while queue or running:
        running = [p for p in running if p.poll() is None]
        while queue and len(running) < args.workers:
            name = queue.pop(0)
            out = os.path.join(args.out_dir, name[:-5])
            os.makedirs(out, exist_ok=True)
            cmd = [sys.executable, "-m", "traffic_drl.cli", "compare", "--config", CONFIG, "--scenarios",
                   os.path.join(args.pool, name), *controllers, "--reference", "plan", "--episodes", str(args.episodes),
                   "--seed-base", "30000", "--out-dir", out]
            running.append(subprocess.Popen(cmd, cwd=ROOT, stdout=open(os.path.join(out, "log.txt"), "w"), stderr=subprocess.STDOUT))
        time.sleep(2)

    rows = []
    for name in scenarios:
        out = os.path.join(args.out_dir, name[:-5])
        with open(os.path.join(out, "compare_episodes.csv")) as f:
            episodes = list(csv.DictReader(f))
        vals = {c: [float(e["mean_total_waiting"]) for e in episodes if e["controller"] == c] for c in LABELS}
        mean = {c: stats.mean(vals[c]) for c in LABELS}

        def verdict(better, worse):
            return compare.verdict(mean[worse], mean[better], stats.welch_t_test(vals[better], vals[worse])["p"], 0.05, 2.0)

        rows.append((name[:-5], mean, {"rule_vs_plan": verdict("rule", "plan"), "best_vs_plan": verdict("best", "plan"),
                                       "old_vs_plan": verdict("old", "plan"), "rule_vs_old": verdict("rule", "old"),
                                       "rule_vs_best": verdict("rule", "best")}))

    def gmean(c, ref):
        return math.exp(sum(math.log((m[c] + 1) / (m[ref] + 1)) for _, m, _ in rows) / len(rows)) - 1

    def tally(key):
        v = [x[key] for _, _, x in rows]
        return f"better in {v.count('better')}, tie or small in {v.count('tie') + v.count('small')}, worse in {v.count('worse')}"

    lines = [f"Four-phase test pool: {len(rows)} scenarios, {args.episodes} episodes per controller each, test seeds from 30000. "
             "Mean vehicles waiting (lower is better). Verdicts need p < 0.05 and a 5% / 2-vehicle change.", "",
             "| Scenario | Current plan (40 s) | Best fixed plan | Old rule | Re-tuned rule | Rule vs plan | Rule vs best fixed |",
             "|---|---|---|---|---|---|---|"]
    lines += [f"| {n} | {m['plan']:.1f} | {m['best']:.1f} | {m['old']:.1f} | {m['rule']:.1f} | {v['rule_vs_plan']} | {v['rule_vs_best']} |"
              for n, m, v in rows]
    lines += ["", f"Re-tuned rule vs current plan: {tally('rule_vs_plan')}.",
              f"Best fixed plan vs current plan: {tally('best_vs_plan')}.",
              f"Old rule settings vs current plan: {tally('old_vs_plan')}.",
              f"Re-tuned rule vs old rule settings: {tally('rule_vs_old')}.",
              f"Re-tuned rule vs best fixed plan: {tally('rule_vs_best')}.", "",
              "Geometric-mean change in waiting vs the current plan: "
              f"best fixed plan {gmean('best', 'plan'):+.1%}, old rule {gmean('old', 'plan'):+.1%}, re-tuned rule {gmean('rule', 'plan'):+.1%}.",
              f"Re-tuned rule vs best fixed plan: {gmean('rule', 'best'):+.1%}."]
    with open(os.path.join(args.out_dir, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(args.out_dir, "summary.json"), "w") as f:
        json.dump({"episodes": args.episodes, "rule": r, "scenarios": {n: {"mean": m, "verdicts": v} for n, m, v in rows}}, f, indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
