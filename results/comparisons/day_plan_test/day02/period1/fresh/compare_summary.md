Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p1 | current | 10.7 +- 0.0 |  |  |  |  | 54.2 | 671 | 41 | reference |
| day02_p1 | no_det | 3.7 +- 0.0 | -65.8% | <0.001 | <0.001 | -150.99 | 18.0 | 689 | 116 | better |
