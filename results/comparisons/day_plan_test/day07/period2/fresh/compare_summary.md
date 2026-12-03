Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p2 | current | 9.1 +- 0.0 |  |  |  |  | 48.6 | 631 | 41 | reference |
| day07_p2 | no_det | 3.2 +- 0.0 | -65.1% | <0.001 | <0.001 | -84.07 | 16.4 | 649 | 116 | better |
