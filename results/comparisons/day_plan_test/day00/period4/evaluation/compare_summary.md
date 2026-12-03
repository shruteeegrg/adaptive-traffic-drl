Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p4 | current | 6.3 +- 0.0 |  |  |  |  | 48.2 | 441 | 41 | reference |
| day00_p4 | retimed | 2.5 +- 0.0 | -59.5% | <0.001 | <0.001 | -58.91 | 19.2 | 451 | 116 | better |
| day00_p4 | rule | 0.5 +- 0.0 | -92.3% | <0.001 | <0.001 | -91.74 | 3.1 | 455 | 185 | better |
