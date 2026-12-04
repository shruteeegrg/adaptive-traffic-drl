Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p1 | current | 8.9 +- 0.0 |  |  |  |  | 48.4 | 627 | 41 | reference |
| day06_p1 | no_det | 3.6 +- 0.0 | -59.6% | <0.001 | <0.001 | -111.85 | 19.1 | 637 | 116 | better |
