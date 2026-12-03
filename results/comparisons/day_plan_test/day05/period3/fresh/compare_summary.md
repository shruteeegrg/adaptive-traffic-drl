Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p3 | current | 51.1 +- 1.7 |  |  |  |  | 72.1 | 1513 | 41 | reference |
| day05_p3 | no_det | 35.7 +- 1.4 | -30.2% | <0.001 | <0.001 | -4.64 | 66.1 | 1572 | 44 | better |
| day05_p3 | with_det | 27.7 +- 0.9 | -45.9% | <0.001 | <0.001 | -8.15 | 53.6 | 1601 | 51 | better |
