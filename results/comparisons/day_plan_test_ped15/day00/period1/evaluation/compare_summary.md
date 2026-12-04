Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p1 | current | 6.5 +- 0.0 |  |  |  |  | 47.1 | 475 | 41 | reference |
| day00_p1 | retimed | 3.4 +- 0.0 | -47.5% | <0.001 | <0.001 | -58.99 | 24.4 | 479 | 78 | better |
| day00_p1 | rule | 2.6 +- 0.0 | -60.2% | <0.001 | <0.001 | -71.77 | 18.3 | 481 | 98 | better |
