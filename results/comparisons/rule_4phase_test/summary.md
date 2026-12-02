Four-phase test pool: 17 scenarios, 20 episodes per controller each, test seeds from 30000. Mean vehicles waiting (lower is better). Verdicts need p < 0.05 and a 5% / 2-vehicle change.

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
