Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p2 | current | 3.5 +- 0.0 |  |  |  |  | 46.9 | 254 | 41 | reference |
| day01_p2 | with_det | 1.0 +- 0.0 | -70.0% | <0.001 | <0.001 | -80.37 | 13.6 | 260 | 94 | better |
