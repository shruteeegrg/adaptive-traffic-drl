Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p1 | current | 6.5 +- 0.0 |  |  |  |  | 47.1 | 475 | 41 | reference |
| day00_p1 | no_det | 2.6 +- 0.0 | -59.8% | <0.001 | <0.001 | -96.50 | 18.5 | 483 | 116 | better |
| day00_p1 | with_det | 0.6 +- 0.0 | -91.4% | <0.001 | <0.001 | -129.84 | 3.5 | 487 | 195 | better |
