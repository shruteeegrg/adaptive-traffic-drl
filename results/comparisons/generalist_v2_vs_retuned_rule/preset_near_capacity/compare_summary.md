Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_near_capacity | fixed | 364.8 +- 6.5 | -0.3% | 0.786 | 0.150 | -0.09 | 62.2 | 1899 | 41 | tie |
| preset_near_capacity | rule | 366.0 +- 6.4 |  |  |  |  | 62.4 | 1895 | 41 | reference |
| preset_near_capacity | old | 388.5 +- 7.2 | +6.2% | <0.001 | <0.001 | +1.55 | 64.0 | 1811 | 41 | worse |
| preset_near_capacity | new | 341.4 +- 6.1 | -6.7% | <0.001 | <0.001 | -1.84 | 60.0 | 1986 | 39 | better |
| preset_near_capacity | rule2 | 340.3 +- 5.8 | -7.0% | <0.001 | <0.001 | -1.96 | 54.6 | 1980 | 63 | better |
