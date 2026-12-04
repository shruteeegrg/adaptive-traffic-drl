Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p4 | current | 9.5 +- 0.0 |  |  |  |  | 49.8 | 649 | 41 | reference |
| day04_p4 | no_det | 3.7 +- 0.0 | -61.1% | <0.001 | <0.001 | -107.96 | 18.9 | 660 | 116 | better |
