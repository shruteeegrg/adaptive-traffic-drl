Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p4 | current | 4.8 +- 0.0 |  |  |  |  | 49.1 | 331 | 41 | reference |
| day07_p4 | cycle60 | 1.8 +- 0.1 | -61.6% | <0.001 | <0.001 | -89.71 | 18.5 | 339 | 116 | better |
| day07_p4 | cycle90 | 2.4 +- 0.1 | -48.5% | <0.001 | <0.001 | -45.86 | 25.0 | 339 | 78 | better |
| day07_p4 | cycle120 | 3.4 +- 0.0 | -27.5% | <0.001 | <0.001 | -48.87 | 35.4 | 336 | 61 | small |
| day07_p4 | cycle160 | 4.5 +- 0.0 | -5.8% | <0.001 | <0.001 | -12.92 | 46.1 | 338 | 44 | small |
