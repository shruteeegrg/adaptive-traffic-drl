Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p4 | current | 4.8 +- 0.0 |  |  |  |  | 49.2 | 331 | 41 | reference |
| day07_p4 | no_det | 1.8 +- 0.0 | -61.6% | <0.001 | <0.001 | -74.59 | 18.6 | 339 | 116 | better |
