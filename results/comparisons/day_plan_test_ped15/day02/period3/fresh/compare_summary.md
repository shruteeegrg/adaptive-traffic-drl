Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p3 | current | 50.1 +- 1.4 |  |  |  |  | 76.7 | 1143 | 41 | reference |
| day02_p3 | no_det | 13.2 +- 0.1 | -73.7% | <0.001 | <0.001 | -17.96 | 34.3 | 1292 | 61 | better |
| day02_p3 | with_det | 10.8 +- 0.2 | -78.5% | <0.001 | <0.001 | -19.02 | 27.9 | 1296 | 71 | better |
