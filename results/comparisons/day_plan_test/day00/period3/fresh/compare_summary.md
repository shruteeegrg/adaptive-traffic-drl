Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p3 | current | 2.5 +- 0.0 |  |  |  |  | 48.7 | 174 | 41 | reference |
| day00_p3 | with_det | 0.1 +- 0.0 | -94.6% | <0.001 | <0.001 | -94.36 | 1.9 | 184 | 69 | better |
