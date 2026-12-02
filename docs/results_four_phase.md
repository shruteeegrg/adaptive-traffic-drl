# A junction that serves one road at a time (four phases)

Most Kathmandu junctions give each road its own green in turn: about 40 s of green, so a road waits about 120 to 130 s on
red (4 x (40 s green + 3 s yellow) = a 172 s cycle). The earlier results were measured on a two-phase junction (north + south
together, then east + west). This page repeats the comparison on the one-road-at-a-time layout, with the junction's current
timing plan as the baseline.

## What changed in the system

- The signal layout is configurable (`phase_plan`, `traffic_drl/layouts.py`): `pairs` (the original) or `one_road_at_a_time`. The
  environment builds the signal program with a proper yellow between phases.
- The density rule keeps the phase order, skips a road nobody is waiting on, and ends a green when it has run its minimum and the
  road has emptied, another road holds more than `ratio` times its vehicles, or the maximum is reached. This is the pattern of a
  standard vehicle-actuated controller (phase skipping, gap-out, max-out).
- The fixed timer takes one green per phase, so the junction's real plan is the baseline. Intake accepts `phases` and
  `current_plan`; the advisor and the report show the plan that was compared against.
- Learned agents are not available for this layout yet (the agent was trained on the two-phase junction).

## Method

- **Pool:** the same train/select/test patterns as `docs/results_generalist_v2.md`, with every road's rate halved (one road at a time
  needs a green per road, so a junction carries about half the per-road volume at the same load). `configs/scenarios/client_pool_4ph`.
- **Tuning (select pool, selection seeds 20000+, 5 episodes per scenario):** `results/tuning/rule_4phase` and `rule_4phase_ext`. Best rule
  `min=5, max=90, ratio=4, gap=1` (2.18, against 2.69 for the two-phase settings and 8.18 for 40 s per road). The score is flat for
  max green 90 to 150 (2.14 to 2.18), so the grid edge does not hide a better setting. The best fixed plan is a shorter green (15 s per
  road, 4.49).
- **Exam (test pool, seeds 30000+, 20 episodes per controller, run once after the settings were fixed):**
  `scripts/eval_layout.py`, output in `results/comparisons/rule_4phase_test`.

## Results

| Scenario | Current plan (40 s) | Best fixed plan | Old rule | Re-tuned rule | Rule vs plan | Rule vs best fixed |
|---|---|---|---|---|---|---|
| preset_balanced | 14.4 | 5.8 | 5.5 | 4.8 | better | small |
| preset_morning_rush | 17.9 | 27.7 | 7.2 | 5.8 | better | better |
| preset_near_capacity | 31.1 | 69.6 | 26.5 | 26.7 | better | better |
| preset_quiet | 3.3 | 1.4 | 1.0 | 0.7 | better | small |
| preset_tidal_swing | 26.0 | 33.5 | 7.5 | 6.3 | better | better |
| test_00 | 3.1 | 1.3 | 0.6 | 0.3 | better | small |
| test_01 | 5.1 | 2.2 | 1.1 | 0.5 | better | small |
| test_02 | 27.7 | 31.9 | 6.0 | 4.3 | better | better |
| test_03 | 227.0 | 265.9 | 217.9 | 202.9 | better | better |
| test_04 | 47.2 | 72.0 | 6.7 | 5.2 | better | better |
| test_05 | 2.5 | 1.1 | 0.2 | 0.1 | better | small |
| test_06 | 13.2 | 5.6 | 5.1 | 3.9 | better | small |
| test_07 | 3.4 | 1.4 | 0.6 | 0.4 | better | small |
| test_08 | 2.5 | 1.1 | 0.4 | 0.2 | better | small |
| test_09 | 8.5 | 3.5 | 2.4 | 1.2 | better | better |
| test_10 | 2.4 | 1.1 | 0.3 | 0.2 | better | small |
| test_11 | 6.0 | 2.5 | 1.1 | 0.6 | better | small |

Re-tuned rule vs current plan: better in 17, tie or small in 0, worse in 0.
Best fixed plan vs current plan: better in 6, tie or small in 5, worse in 6.
Old rule settings vs current plan: better in 16, tie or small in 1, worse in 0.
Re-tuned rule vs old rule settings: better in 1, tie or small in 16, worse in 0.
Re-tuned rule vs best fixed plan: better in 7, tie or small in 10, worse in 0.

Geometric-mean change in waiting vs the current plan: best fixed plan -24.7%, old rule -61.2%, re-tuned rule -67.7%.
Re-tuned rule vs best fixed plan: -57.1%.

## How to read this

- **The re-tuned rule beats the 40 s-per-road plan in all 17 held-out scenarios** and lowers waiting by 68% on average (geometric
  mean). It is also better than the best fixed plan in 7 and never worse (-57% on average).
- **A shorter fixed plan helps in light traffic and hurts in heavy traffic.** The best fixed plan (15 s per road) beats the 40 s plan in 6
  scenarios and loses in 6 (mostly the heavy ones), so no single fixed timer is good for every period, which is the case for an
  adaptive rule or for a timing plan per time of day.
- **Much of the gain is phase skipping.** A fixed plan gives every road 40 s even when it is empty; the rule skips it. That needs vehicle
  detectors on each approach; without detectors, the realistic recommendation is a better fixed plan per time of day.
- **The two-phase rule settings already do most of the work** (-61%); the re-tuning adds a few percent (better than the old settings in 1
  scenario, tied in 16).
- The 40 s plan is the green time reported for Kathmandu junctions, not a measurement of a particular junction. Replace it with the
  real plan before relying on a number.

## Limits

- Simulation of a single four-way, one-lane-per-road junction; pedestrians and crossings are not modelled. With crossings, each phase's
  minimum green must cover the crossing time (about 13 s for a 7 m road), which the rule's 5 s minimum does not.
- The simulator decides every 5 s; real controllers act at finer steps and have their own constraints.
- The rule is a reference design to adapt to the controller a city has, not a drop-in setting. The settings were tuned on simulated traffic.
- The original two-phase junction's yellow is the other axis's yellow phase, so the leaving axis goes straight to red (an all-red
  clearance). The earlier results depend on this and were left as they were; the four-phase layout uses a normal yellow.
