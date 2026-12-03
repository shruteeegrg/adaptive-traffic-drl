Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p4 | current | 6.3 +- 0.0 |  |  |  |  | 48.2 | 441 | 41 | reference |
| day00_p4 | no_det | 3.1 +- 0.0 | -50.7% | <0.001 | <0.001 | -68.40 | 23.4 | 450 | 82 | better |
