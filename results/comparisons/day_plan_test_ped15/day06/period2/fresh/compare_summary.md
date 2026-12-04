Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p2 | current | 2.5 +- 0.0 |  |  |  |  | 50.7 | 170 | 41 | reference |
| day06_p2 | with_det | 0.2 +- 0.0 | -90.5% | <0.001 | <0.001 | -525.12 | 4.1 | 175 | 66 | better |
