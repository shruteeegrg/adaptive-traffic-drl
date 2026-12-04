Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p2 | current | 7.4 +- 0.0 |  |  |  |  | 50.7 | 496 | 41 | reference |
| day00_p2 | retimed | 2.3 +- 0.0 | -68.3% | <0.001 | <0.001 | -73.37 | 15.4 | 509 | 116 | better |
| day00_p2 | rule | 0.6 +- 0.0 | -91.4% | <0.001 | <0.001 | -81.81 | 3.8 | 512 | 199 | better |
