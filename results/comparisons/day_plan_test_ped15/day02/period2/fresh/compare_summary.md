Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p2 | current | 14.6 +- 0.0 |  |  |  |  | 53.4 | 929 | 41 | reference |
| day02_p2 | no_det | 7.1 +- 0.0 | -51.7% | <0.001 | <0.001 | -102.42 | 25.3 | 938 | 82 | better |
