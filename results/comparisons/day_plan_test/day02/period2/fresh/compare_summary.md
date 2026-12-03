Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p2 | current | 14.6 +- 0.0 |  |  |  |  | 53.4 | 929 | 41 | reference |
| day02_p2 | no_det | 5.6 +- 0.1 | -62.1% | <0.001 | <0.001 | -95.23 | 19.7 | 946 | 116 | better |
