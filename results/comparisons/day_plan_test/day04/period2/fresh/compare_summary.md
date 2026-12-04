Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p2 | current | 6.3 +- 0.0 |  |  |  |  | 50.7 | 421 | 41 | reference |
| day04_p2 | no_det | 2.2 +- 0.0 | -65.8% | <0.001 | <0.001 | -95.27 | 16.9 | 429 | 116 | better |
