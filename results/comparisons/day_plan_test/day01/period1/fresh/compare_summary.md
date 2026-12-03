Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p1 | current | 28.8 +- 0.8 |  |  |  |  | 66.1 | 1086 | 41 | reference |
| day01_p1 | no_det | 8.3 +- 0.1 | -71.3% | <0.001 | <0.001 | -16.73 | 24.0 | 1150 | 83 | better |
| day01_p1 | with_det | 5.7 +- 0.1 | -80.3% | <0.001 | <0.001 | -18.82 | 16.2 | 1154 | 124 | better |
