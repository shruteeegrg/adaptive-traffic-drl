# Adaptive Traffic Signal Control System using Deep Reinforcement Learning

Final Year Project (CIS017-3) — University of Bedfordshire
Student: Shruti Gurung (2337686) · Supervisor: Pawan KC

## Overview

This project builds a Deep Q-Network (DQN) agent, implemented from scratch
(no Stable-Baselines or other high-level RL libraries), to control traffic
signal phases at a simulated urban intersection in
[SUMO (Simulation of Urban Mobility)](https://sumo.dlr.de/docs/), and
compares its performance against a standard fixed-time controller.

**The deliverable is a product, not a script:** `traffic_drl` is an
installable, config-driven Python package with a CLI (`traffic-drl`) and
an interactive demo app, not code hardcoded to one intersection file. See
`docs/project/DELIVERABLES.md` for the full breakdown — the product is deliverable #0,
with the contextual report, dashboard, and final report as supporting
evidence and documentation of it.

See `docs/project/Project_Proposal.pdf` (Part 1) for the full abstract, objectives, and
risk analysis.

## Quickstart

```bash
pip install -e ".[sumo]"               # the [sumo] extra installs the SUMO simulator itself (eclipse-sumo)
traffic-drl serve                      # Signal Studio, the client web app: build traffic, compare live, get a verdict and report, train an agent (needs SUMO)
traffic-drl demo                       # the earlier Streamlit demo: fixed timer vs density rule vs DQN, side by side (needs SUMO)
traffic-drl compare --config configs/dqn_v_dqfd.yaml --scenarios tidal,rush_hour \
    --controller fixed --controller "rule=actuated:min=5,max=40,ratio=1.5,gap=1" \
    --controller dqn=dqn:models/dqfd_rush_s2.npz@configs/dqn_v_dqfd.yaml \
    --reference rule --episodes 100 --seed-base 30000
```

`compare` prints the mean waiting with a 95% confidence interval, Welch and paired t-tests, Cohen's d and a verdict
that needs both statistical and practical significance. Train an agent with `traffic-drl train` or run a seed sweep with
`traffic-drl sweep` (see `configs/` for the recipes).

**A timing for every part of the day** (in the style of Google's Green Light): describe the day as periods with vehicle counts
per road (see `intake.build_day`), then

```bash
traffic-drl advise-day --spec day.yaml --episodes 30 --out-dir out/day     # every green at least 15 s (--min-green); or the "Day plan" tab in Signal Studio
```

For each period it tests the current plan, re-timed fixed plans (cycle 60 to 160 s, green split in proportion to traffic) and the
density rule on the same traffic, and recommends one option without detectors (a fixed timetable) and one with detectors.
It writes `day_advice.json` and `report.html`. Checked on 32 periods of random unseen days: every changed recommendation beat the current 40 s plan on fresh seeds and the claimed gains matched: -39% waiting without detectors and -56% with, with every green at least 15 s so pedestrians can cross (`docs/results_day_plan.md`; the 40 s baseline is a weak plan, so the size of the gain depends on the real current plan).

After a plan has been applied, `traffic-drl impact --advice day_advice.json --observed counts.yaml` (or the box under the day result in Signal Studio) compares counted stopped vehicles before and after with the predicted change and says whether it worked, helped less than predicted, made no clear difference, or got worse. It rarely raises a false alarm but needs about 10 counts per period to catch most real improvements (`docs/results_impact_report.md`).

## Windows installer (for markers)

`installer/` builds `SignalStudio_Setup.exe`, a one-click Windows installer that carries its own Python and SUMO, so nothing else
needs installing. To build it on a Windows PC with Inno Setup 6 installed, run from the project folder:
`powershell -ExecutionPolicy Bypass -File installer\build_windows.ps1`. It writes `build\SignalStudio_Setup.exe`
(the same build runs on GitHub: Actions > "Build Windows installer"). After installing, start "Signal Studio" from the Start menu.

## Results at a glance

The question: *when is a learned signal controller worth it against a simple, well-tuned rule?* All numbers are 100
episodes on seeds nobody trained or tuned on; the full table with every trained agent is `docs/results_final.md`.

- A **density rule** (count vehicles, give green to the busier road, as Lalitpur's 2024 lights do) beats a fixed timer in all
  16 cells of a demand-by-unevenness grid, by 20 to 98% (`figures/report/regime_map.png`).
- A **DQN trained from the rule's demonstrations** (frozen demonstration buffer plus a margin loss) matches the rule, and in
  heavy, uneven or near-capacity traffic some agents are 5 to 14% better. This is seed-dependent: other agents tie or are a few percent worse.
- A **single model for every demand pattern**: trained on cars-only traffic it did not match the rule on unseen demand (negative result). Retrained on client-style traffic (mixed vehicles, turning, quiet to near capacity) the generalist v2 beat the original cars-only-tuned rule in 6 of 17 held-out scenarios, but that rule was mis-tuned for mixed traffic: re-tuned, the rule is 11% better and the agent is only 1% ahead of it (better in 4, worse in 1). The honest claim is that the agent matches a well-tuned rule (`docs/results_generalist_v2.md`, `docs/results_retuned_rule.md`).
- **One road at a time** (the usual Kathmandu arrangement, about 40 s green and 120 s red per road): the density rule, re-tuned for this layout, beats the 40 s-per-road plan in all 17 held-out scenarios (-68% waiting on average) and the best fixed plan in 7 (`docs/results_four_phase.md`).
- Plain DQN training was unstable and lost to the rule; the demonstrations are what made it reliable.

Limits: one junction, one lane per road, two signal layouts (opposite roads together, or one road at a time as at most Kathmandu junctions; see `docs/results_four_phase.md`; learned agents exist for the first only; no pedestrians); the vehicle mix (62% motorcycles, 22% cars, 8% buses, 8% light goods)
is an assumption to be checked against its source; motorcycles queue in single file; the density rule's results in `docs/results_final.md` use settings tuned on cars-only traffic; for mixed client traffic the rule is re-tuned (`min=5, max=40, ratio=1.5, gap=1`).

## Sign-in, roles and approval

By default Signal Studio runs open (no sign-in) and says so on screen. Creating the first account turns sign-in on:

```bash
traffic-drl users add asha --role admin --display-name "Asha Admin"   # asks for a password; sign-in is now ON
traffic-drl users list | role | disable | enable | reset-password | activity
TRAFFIC_DRL_AUTH=required traffic-drl serve                           # refuse to start with no accounts
```

Two roles. Anyone can **create an account** on the sign-in page (it is always a **user**: watch the live demo, test and train). Only an **admin** sees the people-and-roles page, can switch people off, reset passwords and make another admin. Accounts live in `<workspace>/auth/users.json` (scrypt-hashed passwords, no database needed) and every sign-in and change is appended to `auth/audit.jsonl`. Accounts made under the earlier four-role scheme count as users.

## Junction shapes

Besides the four-way junction, "Plan the day" supports a **three-way (T) junction**: a through road (east and west) with one side road from the south, run either as "main road together, side road alone" or one road at a time. In a spec file use `phases: t_major_together` or `phases: t_one_road_at_a_time` (the phases name the shape; `junction: three_way` is optional and checked). The T network is `configs/t_junction.net.xml`, built by `scripts/generate_t_network.sh`; each road has its own column in the traffic sheet (`/api/templates/traffic_t.csv`). The side road splits its traffic half left, half right. The smart timing's default settings for a T are borrowed from the four-way junction and are not tuned for it: use `advise-day --tune-rule`. Not yet supported: more than one lane per road, protected left-turn phases, pedestrian crossings, and the live demo (four-way only).

## Repository structure

```
traffic_drl/          installable package
  cli.py               CLI entry point (train / sweep / compare / intake / advise / advise-day / report / train-job / serve / demo)
  env/                 config-driven SUMO/TraCI environment wrapper
  agent/               Q-table baseline + hand-written MLP + DQN agent
  baseline/            fixed-time controller and the density rule (the benchmark to beat)
  intake.py advisor.py report.py training_job.py pool.py   the product pipeline: client traffic -> verdict -> report -> own agent
  web/                 Signal Studio, the FastAPI web app (server.py + static front end)
  app.py demo_core.py  the earlier Streamlit demo
  stats.py compare.py sweep.py viz/   statistics, head-to-head comparison, seed sweeps, plots
configs/               SUMO network/route files, recipes (dqn_*.yaml), scenarios/ (rush_hour, tidal, grid/, pool/, client_pool/)
models/                shipped trained agents and manifest.json (gen_v2.npz is the default generalist)
checkpoints/           the few committed checkpoints the demo needs (the rest is gitignored)
scripts/               pool generators, tuning, generalist training/exam, results table and figure builders
results/               raw experiment outputs, see results/README.md
  comparisons/ sweeps/ training/ tuning/
figures/               figures used in the report (report/) and early training curves
docs/                  final_report/ (final report PDF and Word), result tables, architecture, diagrams, project/ (proposal, deliverables, workflow)
poster/                the A1 expo poster (PDF)
logs/                  weekly logs, one file per week
tests/                 unit and integration tests
projects/  runs/       local working folders (client jobs, training runs); gitignored
pyproject.toml         makes the repo `pip install -e`-able, defines the `traffic-drl` CLI
```

## Workflow

- `main` is protected. All work happens on a weekly feature branch
  (`week-01-env-setup`, `week-02-sumo-network`, ...) merged via a Pull
  Request.
- Each PR description doubles as that week's log entry (mirrored into
  `logs/week-XX.md`): what was accomplished the previous week, what's
  planned for the current week.
- Commits should land through the week as work happens, not as a single
  end-of-week dump — the commit history is what backs up the weekly log.
- The weekly log is only considered valid if the corresponding work is
  reflected in commits/PRs in this repo.

See `docs/project/WORKFLOW.md` for full branch/PR conventions.

## 10-week plan

| Week | Focus | Deliverable |
|---|---|---|
| 1 | Repo + environment + package setup | Repo live, collaborator added, Python env + SUMO/TraCI installed and pinned, `pyproject.toml` + CLI skeleton (`traffic-drl` runs with stub subcommands) |
| 2 | SUMO network + config schema | Hand-built single-intersection `.net.xml`/`.rou.xml`, YAML config schema for intersection layout, config-driven TraCI env wrapper (no hardcoded paths) |
| 3 | Baseline Q-table agent | Q-table RL agent on a simplified single-lane state space, wired into `traffic-drl train --agent qtable` |
| 4 | State/reward design + NN architecture | Full intersection state/action/reward design (config-driven hyperparams); hand-written neural net unit-tested on dummy data |
| 5 | DQN training loop | Replay buffer, target network, epsilon-greedy policy, backprop step, wired into `traffic-drl train --agent dqn` |
| 6 | Training & convergence debugging | Reward-curve tracking, hyperparameter sweeps, model checkpointing (`checkpoints/dqn_final.npz`) |
| 7 | Visualization module | `traffic_drl/viz` — plots from saved logs, wired into `traffic-drl evaluate` |
| 8 | Fixed-timer baseline + scenarios + demo app v1 | Baseline controller + `rush_hour`/`low_traffic` scenario configs; `traffic-drl compare` working; first working version of the Streamlit demo app |
| 9 | Comparative analysis + app polish | Aggregated metrics via `traffic-drl compare`, statistical comparison, results section drafted; side-by-side view in the demo app |
| 10 | Final report + product polish | Final report complete; fresh-clone `pip install -e .` + `traffic-drl demo` verified working end-to-end; final PR merged |

## Setup

```bash
conda env create -f environment.yml
conda activate traffic-drl
pip install -e .
```

Running simulations (training, `compare`, the live demo) needs the SUMO simulator. The easiest way is the PyPI package:
`pip install -e ".[sumo]"` (or `pip install eclipse-sumo` into the active environment). Alternatively install SUMO from
https://sumo.dlr.de/docs/Installing/index.html and set `SUMO_HOME`. The tests, `scripts/build_results.py` and the
"Test results" tab of the demo do not need SUMO.

Sanity-check the environment (Week 2 onward):

```bash
traffic-drl env-check --config configs/intersection.yaml
```

## Status

All implementation, experiments and the results table are complete (`docs/results_final.md`). The weekly logs in `logs/` record
what was tried in order, including the dead ends. The final report is `docs/final_report/Final_Report_Shruti_Gurung- Adaptive Traffic Signal Control.pdf` and the expo poster is `poster/poster_A1.pdf`.

Reproduce the headline numbers: `python scripts/build_results.py` rebuilds the table and figure from the saved
`results_compare_*` folders; `traffic-drl compare` (above) regenerates any single cell on a machine with SUMO.
