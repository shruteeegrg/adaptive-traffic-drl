Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_balanced | fixed | 41.8 +- 3.2 | +20.3% | 0.014 | 0.010 | +0.82 | 44.6 | 1819 | 41 | worse |
| preset_balanced | rule | 34.7 +- 4.7 |  |  |  |  | 39.2 | 1836 | 43 | reference |
| preset_balanced | old | 9.8 +- 1.3 | -71.7% | <0.001 | <0.001 | -3.39 | 15.8 | 1954 | 87 | better |
| preset_balanced | new | 8.8 +- 2.1 | -74.6% | <0.001 | <0.001 | -3.33 | 13.0 | 1939 | 110 | better |
| preset_balanced | rule2 | 18.6 +- 3.7 | -46.3% | <0.001 | <0.001 | -1.77 | 25.0 | 1901 | 79 | better |
