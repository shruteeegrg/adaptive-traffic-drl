Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p3 | current | 15.6 +- 0.0 |  |  |  |  | 50.6 | 1043 | 41 | reference |
| day04_p3 | no_det | 8.4 +- 0.0 | -45.9% | <0.001 | <0.001 | -102.27 | 27.1 | 1054 | 78 | better |
| day04_p3 | with_det | 5.1 +- 0.1 | -67.2% | <0.001 | <0.001 | -86.25 | 16.0 | 1065 | 154 | better |
