Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p2 | current | 7.3 +- 0.0 |  |  |  |  | 50.6 | 496 | 41 | reference |
| day00_p2 | no_det | 3.1 +- 0.0 | -58.3% | <0.001 | <0.001 | -69.25 | 20.6 | 503 | 78 | better |
