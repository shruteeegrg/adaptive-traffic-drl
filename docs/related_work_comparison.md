# Related open-source projects: how Signal Studio compares

Search done on 2026-12-06 with the `gh search repos` command (sorted by stars) over topics and keywords such as *sumo traffic signal*, *traffic-signal-control*, *traffic-light dqn*, *resco*, *max-pressure sumo*, *nepal / kathmandu traffic*. Star counts are as of that date. "Checked" means I read the project's README or repository page; "background" means it is from general knowledge of the literature and was not re-verified here.

## Headline finding

- **No public repository does traffic-signal control for Nepal or Kathmandu.** The only Nepal-related results were a congestion predictor, an accident-data project, a dashboard mock-up, and a one-line "signal durations in Nepal" repository (1 star each or fewer). None controls a signal.
- Most projects are **"train a DQN or PPO agent on a single simulated four-way junction and show it beats a fixed timer"**. A few better ones add stronger baselines. Almost none ship a product a traffic office could use.

## The projects

| Project | Stars | What it is | Checked |
|---|---|---|---|
| [LucasAlegre/sumo-rl](https://github.com/LucasAlegre/sumo-rl) | 1,104 | The standard SUMO + Gymnasium/PettingZoo environment for RL signal control (single and multi-agent); a library, not an advisor | README |
| [AndreaVidali/Deep-QLearning-Agent-for-Traffic-Signal-Control](https://github.com/AndreaVidali/Deep-QLearning-Agent-for-Traffic-Signal-Control) | 509 | PyTorch DQN on one four-way SUMO junction; CLI, plots; originally a thesis project | README |
| [docwza/sumolights](https://github.com/docwza/sumolights) | 340 | DQN and DDPG compared with Webster, max-pressure and self-organising lights; companion arXiv paper | README |
| [Ujwal2910/Smart-Traffic-Signals-in-India...](https://github.com/Ujwal2910/Smart-Traffic-Signals-in-India-using-Deep-Reinforcement-Learning-and-Advanced-Computer-Vision) | 216 | DQN with computer-vision queue estimation, single and two junctions, aimed at Indian traffic; the closest in spirit to ours (developing-country focus) | README |
| [Pi-Star-Lab/RESCO](https://github.com/Pi-Star-Lab/RESCO) | 192 | NeurIPS 2021 benchmark; real-world scenarios (Cologne, Luxembourg, Salt Lake City); fixed-time, max-pressure and max-wave baselines | README |
| [wingsweihua/IntelliLight](https://github.com/wingsweihua/IntelliLight) | 224 | KDD 2018 paper code; the reward and state design many later projects copy | README |
| [aadi1011/Traffic-Light-Optimization-With-Reinforcement-Learning](https://github.com/aadi1011/Traffic-Light-Optimization-With-Reinforcement-Learning) | 49 | Student-style DQN on SUMO | description |
| [Kamal-Panchal98/Smart-Traffic-Light-Management-System](https://github.com/Kamal-Panchal98/Smart-Traffic-Light-Management-System) | 26 | RL on a San Jose grid; before-and-after waiting time; mentions FastAPI | README |
| [TranBaDat2607/traffic-signal-control-rl](https://github.com/TranBaDat2607/traffic-signal-control-rl) | 0 (new) | Course/thesis template: DQN vs fixed-time, max-pressure, random; 100 held-out seeds, paired confidence intervals, 3 training seeds, 53 tests | README |
| [SaixAbhinav/smart-signal](https://github.com/SaixAbhinav/smart-signal) | 1 (new) | PPO vs fixed, actuated, max-pressure; live side-by-side dashboard; min/max green enforced | README |
| [taekim0508/xcps](https://github.com/taekim0508/xcps) | 0 (new) | Explainable controller (fixed, queue rule, tabular Q); a safety monitor; HTML report; the rule beat the learned policy | README |
| [Onabanjomicheal/Adaptive-Traffic-Signal-DQN](https://github.com/Onabanjomicheal/Adaptive-Traffic-Signal-DQN) | 1 | DQN on real Lagos junctions from OpenStreetMap; claims 59% faster clearance; baselines are fixed-time and Q-learning only | README |

## Side by side (our project against the closest ones)

| | **Signal Studio (ours)** | sumo-rl | Vidali DQN | sumolights | RESCO | TranBaDat | smart-signal | xcps |
|---|---|---|---|---|---|---|---|---|
| Stars | not checked | 1,104 | 509 | 340 | 192 | 0 | 1 | 0 |
| RL agent written from scratch (no RL library) | **Yes (numpy DQN + demonstrations)** | No (library) | No (PyTorch) | No | No | No (PyTorch) | No (SB3) | Yes (tabular) |
| Density / actuated rule baseline | **Yes, tuned** | No | No | Webster, max-pressure, SOTL | Max-pressure, max-wave | Max-pressure | Actuated, max-pressure | Queue rule |
| Fixed-time baseline | Yes (current plan and retimed) | Via config | **No** (code read: the test only runs the trained agent) | Webster | Yes | Yes | Yes | Yes (tuned) |
| Statistical test and practical-significance rule | **Yes** (Welch, paired, 5% and 2-vehicle floor) | No | No | Paper | Paper | **Yes** (paired CIs) | Basic | Held-out suites |
| Honest "rule beats the agent" finding | **Yes** | n/a | No | n/a | Paper reports static methods are strong (background) | Partly | n/a | **Yes** |
| Web app for non-programmers | **Yes** (plan the day, reports, import, sign-in) | No | No | No | No | No | Dashboard | HTML report |
| Day plan across parts of the day | **Yes** | No | No | No | No | No | Three demand profiles | No |
| "Did it work?" check against real counts | **Yes** | No | No | No | No | No | No | No |
| Spreadsheet import, roles, approval, audit log | **Yes** | No | No | No | No | No | No | No |
| Accessibility audit (axe) and phone checks | **Yes** | No | No | No | No | No | No | No |
| Unit tests | 341 | not checked | none (code read) | not checked | not checked | 53 (per README) | not checked | not checked |
| Real-world or real-data scenarios | **No** | Some examples | No | No | **Yes** (3 cities) | No | No (deliberately) | No |
| Multi-junction / multi-agent | **No** | **Yes** | No | Yes | **Yes** | No | No | No |
| Multi-lane, T-junctions, pedestrians | **No** | Via network | No | Yes (networks) | Yes | No | No | Pedestrian mentioned |
| Local context (Nepal) | **Yes** | No | No | No | No | No | No | No |
| Licence in repo | **None yet** | MIT | MIT | GPL-3 | GPL-3 | Other | none | none |

## Where we are ahead

1. **A finished product, not just a model.** Nothing I found combines a plain-language advisor, a day plan, a "did it work" check, spreadsheet import, sign-in with approvals, and an accessibility audit. Most repositories stop at a training script and a plot.
2. **Evaluation discipline.** Only TranBaDat's repository (new, 0 stars) matches our held-out seeds, paired tests and practical-significance rule.
3. **Honest conclusion.** We report that a simple density rule beats our learned agent. The projects that credibly agree are xcps and (from the literature) RESCO. The many that report only "RL beats fixed timer" are weaker evidence.
4. **Local focus.** There is no competing Nepal-specific signal tool in public repositories.

## Where we are behind (be honest about these)

1. **Single-lane four-way junction only.** sumo-rl, sumolights and RESCO handle multi-junction networks and multi-agent control; RESCO uses real-world scenarios. Our scenario has no real calibration data.
2. **No pedestrians modelled.** (xcps mentions them; most others do not either.)
3. **Community and visibility.** 0 stars, no licence file, no published paper or demo URL. Smart-signal has a hosted live demo; sumo-rl has online docs.
4. **Uses a hand-made network.** No OpenStreetMap or real Kathmandu junction geometry (the Lagos project did this from OSM).

## What this suggests for the project

- **Keep the story:** "an explainable density rule gets most of the gain; we built a DQN from scratch to test whether learning adds more, and in a fair test it did not." It is supported by xcps and RESCO and is a stronger claim than most.
- **Highest-value gaps to close, in order:** a licence and a public demo; one real Kathmandu junction built from OpenStreetMap and its real counts; three-way and multi-lane junctions; pedestrians.
- **Borrow ideas:** TranBaDat's multiple training seeds and "no controller wins by keeping vehicles out" check; smart-signal's side-by-side live dashboard and hosted demo; xcps's independent safety monitor and "why this and not that" explanations.

## Limits of this search

- GitHub search matches words in names and descriptions, so projects with unusual wording can be missed. Searches in other languages (Chinese, Portuguese) were not done beyond what the English terms surfaced.
- Star counts are a popularity signal, not a quality signal; several of the best-engineered projects here are new with 0 stars.
- I read READMEs, not code, so claims about what a project does come from its own description.
- Papers and GitLab, Gitee or Hugging Face projects were not searched.
