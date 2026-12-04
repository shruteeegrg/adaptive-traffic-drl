Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p3 | current | 29.1 +- 1.1 |  |  |  |  | 65.5 | 1119 | 41 | reference |
| day07_p3 | retimed | 9.9 +- 0.2 | -66.1% | <0.001 | <0.001 | -11.25 | 27.9 | 1189 | 82 | better |
| day07_p3 | rule | 6.3 +- 0.1 | -78.4% | <0.001 | <0.001 | -13.45 | 17.3 | 1195 | 120 | better |
