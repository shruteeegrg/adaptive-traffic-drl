Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p4 | current | 5.9 +- 0.0 |  |  |  |  | 47.1 | 421 | 41 | reference |
| day01_p4 | no_det | 3.1 +- 0.0 | -47.2% | <0.001 | <0.001 | -46.80 | 24.5 | 427 | 82 | better |
