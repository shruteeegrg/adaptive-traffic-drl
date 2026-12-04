Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p1 | current | 28.8 +- 0.8 |  |  |  |  | 66.1 | 1086 | 41 | reference |
| day01_p1 | no_det | 10.4 +- 0.1 | -64.0% | <0.001 | <0.001 | -15.10 | 30.4 | 1146 | 61 | better |
