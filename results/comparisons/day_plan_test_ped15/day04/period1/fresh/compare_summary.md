Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p1 | current | 3.9 +- 0.0 |  |  |  |  | 45.7 | 294 | 41 | reference |
| day04_p1 | with_det | 1.0 +- 0.0 | -74.9% | <0.001 | <0.001 | -89.16 | 11.0 | 303 | 94 | better |
