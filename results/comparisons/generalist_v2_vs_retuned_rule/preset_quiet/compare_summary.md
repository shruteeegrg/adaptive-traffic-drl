Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_quiet | fixed | 1.8 +- 0.0 | +273.6% | <0.001 | <0.001 | +54.48 | 12.6 | 475 | 41 | small |
| preset_quiet | rule | 0.5 +- 0.0 |  |  |  |  | 2.9 | 482 | 53 | reference |
| preset_quiet | old | 1.0 +- 0.0 | +113.0% | <0.001 | <0.001 | +18.17 | 7.0 | 480 | 48 | small |
| preset_quiet | new | 0.5 +- 0.0 | +2.2% | 0.260 | 0.056 | +0.36 | 3.0 | 482 | 51 | tie |
| preset_quiet | rule2 | 0.5 +- 0.0 | -2.8% | 0.109 | 0.043 | -0.52 | 2.8 | 482 | 64 | tie |
