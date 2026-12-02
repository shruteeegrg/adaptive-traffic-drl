Test pool: 17 scenarios, 20 episodes per controller each, test seeds from 30000. Mean vehicles waiting (lower is better). Verdicts need p < 0.05 and a 5% / 2-vehicle change.

| Scenario | Fixed | Rule | Old generalist | New agent | New vs rule | New vs old |
|---|---|---|---|---|---|---|
| preset_balanced | 41.8 | 34.7 | 26.2 | 9.8 | better | better |
| preset_morning_rush | 157.8 | 84.0 | 110.4 | 70.8 | better | better |
| preset_near_capacity | 364.8 | 366.0 | 388.5 | 341.4 | better | better |
| preset_quiet | 1.8 | 0.5 | 1.0 | 0.5 | tie | small |
| preset_tidal_swing | 184.9 | 117.4 | 146.9 | 96.6 | better | better |
| test_00 | 1.6 | 0.2 | 1.0 | 0.2 | tie | small |
| test_01 | 2.8 | 0.8 | 1.3 | 0.7 | small | small |
| test_02 | 210.8 | 142.8 | 147.7 | 130.9 | better | better |
| test_03 | 716.8 | 715.3 | 777.0 | 724.6 | small | better |
| test_04 | 96.6 | 4.0 | 3.9 | 5.1 | small | small |
| test_05 | 1.2 | 0.1 | 0.6 | 0.1 | small | small |
| test_06 | 94.5 | 89.0 | 83.7 | 51.5 | better | better |
| test_07 | 1.6 | 0.2 | 0.8 | 0.4 | small | small |
| test_08 | 1.1 | 0.1 | 0.5 | 0.0 | small | small |
| test_09 | 5.0 | 2.6 | 2.8 | 2.2 | small | small |
| test_10 | 1.1 | 0.1 | 0.2 | 0.1 | small | small |
| test_11 | 3.2 | 0.5 | 0.9 | 0.5 | small | small |

New agent vs rule: better in 6, tie or small in 11, worse in 0 scenarios.
Old generalist vs rule: better in 2, tie or small in 11, worse in 4.
New agent vs old generalist: better in 7, tie or small in 10, worse in 0.

Geometric mean change in waiting (relative to the rule): fixed +91.5%, old generalist +17.7%, new agent -12.3%.
New agent vs old generalist: -25.5%.

Re-tuned rule (actuated:min=5,max=40,ratio=1.5,gap=1):
| Scenario | Rule | Re-tuned rule | New agent | Re-tuned vs rule | New vs re-tuned |
|---|---|---|---|---|---|
| preset_balanced | 34.7 | 18.6 | 9.8 | better | better |
| preset_morning_rush | 84.0 | 75.3 | 70.8 | better | tie |
| preset_near_capacity | 366.0 | 340.3 | 341.4 | better | tie |
| preset_quiet | 0.5 | 0.5 | 0.5 | tie | small |
| preset_tidal_swing | 117.4 | 106.6 | 96.6 | better | better |
| test_00 | 0.2 | 0.1 | 0.2 | small | small |
| test_01 | 0.8 | 0.3 | 0.7 | small | small |
| test_02 | 142.8 | 141.8 | 130.9 | tie | better |
| test_03 | 715.3 | 674.2 | 724.6 | better | worse |
| test_04 | 4.0 | 4.6 | 5.1 | small | tie |
| test_05 | 0.1 | 0.0 | 0.1 | small | small |
| test_06 | 89.0 | 69.7 | 51.5 | better | better |
| test_07 | 0.2 | 0.2 | 0.4 | small | small |
| test_08 | 0.1 | 0.0 | 0.0 | small | small |
| test_09 | 2.6 | 1.8 | 2.2 | small | small |
| test_10 | 0.1 | 0.1 | 0.1 | small | small |
| test_11 | 0.5 | 0.3 | 0.5 | small | small |

Re-tuned rule vs original rule: better in 6, tie or small in 11, worse in 0.
New agent vs re-tuned rule: better in 4, tie or small in 12, worse in 1.
Geometric mean waiting vs original rule: re-tuned rule -11.3%; new agent vs re-tuned rule -1.2%.
