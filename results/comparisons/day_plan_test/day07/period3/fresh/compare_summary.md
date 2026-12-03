Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p3 | current | 29.0 +- 1.1 |  |  |  |  | 64.8 | 1118 | 41 | reference |
| day07_p3 | no_det | 9.7 +- 0.2 | -66.5% | <0.001 | <0.001 | -11.41 | 27.4 | 1189 | 82 | better |
| day07_p3 | with_det | 6.4 +- 0.1 | -78.0% | <0.001 | <0.001 | -13.52 | 17.6 | 1194 | 118 | better |
