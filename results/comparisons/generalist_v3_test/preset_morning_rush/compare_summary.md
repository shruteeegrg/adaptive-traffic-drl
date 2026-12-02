Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_morning_rush | fixed | 157.8 +- 3.9 | +87.9% | <0.001 | <0.001 | +8.03 | 41.6 | 1653 | 41 | worse |
| preset_morning_rush | rule | 84.0 +- 4.7 |  |  |  |  | 33.5 | 1943 | 54 | reference |
| preset_morning_rush | old | 70.8 +- 5.2 | -15.6% | <0.001 | <0.001 | -1.24 | 34.8 | 1980 | 53 | better |
| preset_morning_rush | new | 76.9 +- 6.8 | -8.4% | 0.085 | 0.109 | -0.56 | 43.3 | 1972 | 46 | tie |
| preset_morning_rush | rule2 | 75.3 +- 6.1 | -10.3% | 0.024 | <0.001 | -0.74 | 40.7 | 1967 | 66 | better |
