Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p3 | current | 29.0 +- 1.1 |  |  |  |  | 64.8 | 1118 | 41 | reference |
| day07_p3 | no_det | 11.3 +- 0.1 | -61.2% | <0.001 | <0.001 | -10.62 | 31.9 | 1181 | 61 | better |
| day07_p3 | with_det | 9.2 +- 0.1 | -68.4% | <0.001 | <0.001 | -11.82 | 25.8 | 1191 | 79 | better |
