Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p2 | current | 5.3 +- 0.0 |  |  |  |  | 48.4 | 375 | 41 | reference |
| day05_p2 | no_det | 1.8 +- 0.0 | -66.9% | <0.001 | <0.001 | -65.46 | 15.5 | 385 | 116 | better |
