Test pool: 17 scenarios, 20 episodes per controller each, test seeds from 30000. Mean vehicles waiting (lower is better). Verdicts need p < 0.05 and a 5% / 2-vehicle change.

| Scenario | Fixed | Rule | Old generalist | New agent | New vs rule | New vs old |
|---|---|---|---|---|---|---|
| preset_balanced | 41.8 | 34.7 | 9.8 | 8.8 | better | tie |
| preset_morning_rush | 157.8 | 84.0 | 70.8 | 76.9 | tie | tie |
| preset_near_capacity | 364.8 | 366.0 | 341.4 | 347.9 | small | tie |
| preset_quiet | 1.8 | 0.5 | 0.5 | 0.5 | tie | small |
| preset_tidal_swing | 184.9 | 117.4 | 96.6 | 114.4 | tie | worse |
| test_00 | 1.6 | 0.2 | 0.2 | 0.1 | small | small |
| test_01 | 2.8 | 0.8 | 0.7 | 0.3 | small | small |
| test_02 | 210.8 | 142.8 | 130.9 | 142.5 | tie | worse |
| test_03 | 716.8 | 715.3 | 724.6 | 766.7 | worse | worse |
| test_04 | 96.6 | 4.0 | 5.1 | 4.2 | tie | small |
| test_05 | 1.2 | 0.1 | 0.1 | 0.0 | small | small |
| test_06 | 94.5 | 89.0 | 51.5 | 47.8 | better | tie |
| test_07 | 1.6 | 0.2 | 0.4 | 0.2 | small | small |
| test_08 | 1.1 | 0.1 | 0.0 | 0.0 | small | tie |
| test_09 | 5.0 | 2.6 | 2.2 | 1.7 | small | small |
| test_10 | 1.1 | 0.1 | 0.1 | 0.1 | small | small |
| test_11 | 3.2 | 0.5 | 0.5 | 0.3 | small | small |

New agent vs rule: better in 2, tie or small in 14, worse in 1 scenarios.
Old generalist vs rule: better in 6, tie or small in 11, worse in 0.
New agent vs old generalist: better in 0, tie or small in 14, worse in 3.

Geometric mean change in waiting (relative to the rule): fixed +91.5%, old generalist -12.3%, new agent -16.0%.
New agent vs old generalist: -4.2%.

Re-tuned rule (actuated:min=5,max=40,ratio=1.5,gap=1):
| Scenario | Rule | Re-tuned rule | New agent | Re-tuned vs rule | New vs re-tuned |
|---|---|---|---|---|---|
| preset_balanced | 34.7 | 18.6 | 8.8 | better | better |
| preset_morning_rush | 84.0 | 75.3 | 76.9 | better | tie |
| preset_near_capacity | 366.0 | 340.3 | 347.9 | better | tie |
| preset_quiet | 0.5 | 0.5 | 0.5 | tie | tie |
| preset_tidal_swing | 117.4 | 106.6 | 114.4 | better | worse |
| test_00 | 0.2 | 0.1 | 0.1 | small | tie |
| test_01 | 0.8 | 0.3 | 0.3 | small | tie |
| test_02 | 142.8 | 141.8 | 142.5 | tie | tie |
| test_03 | 715.3 | 674.2 | 766.7 | better | worse |
| test_04 | 4.0 | 4.6 | 4.2 | small | small |
| test_05 | 0.1 | 0.0 | 0.0 | small | tie |
| test_06 | 89.0 | 69.7 | 47.8 | better | better |
| test_07 | 0.2 | 0.2 | 0.2 | small | tie |
| test_08 | 0.1 | 0.0 | 0.0 | small | tie |
| test_09 | 2.6 | 1.8 | 1.7 | small | tie |
| test_10 | 0.1 | 0.1 | 0.1 | small | tie |
| test_11 | 0.5 | 0.3 | 0.3 | small | small |

Re-tuned rule vs original rule: better in 6, tie or small in 11, worse in 0.
New agent vs re-tuned rule: better in 2, tie or small in 13, worse in 2.
Geometric mean waiting vs original rule: re-tuned rule -11.3%; new agent vs re-tuned rule -5.4%.
