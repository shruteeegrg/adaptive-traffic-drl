Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p1 | current | 7.4 +- 0.0 |  |  |  |  | 47.3 | 544 | 41 | reference |
| day07_p1 | no_det | 2.7 +- 0.0 | -64.1% | <0.001 | <0.001 | -102.44 | 16.4 | 549 | 116 | better |
