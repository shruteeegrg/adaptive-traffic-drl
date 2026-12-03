Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p1 | current | 7.4 +- 0.0 |  |  |  |  | 47.2 | 544 | 41 | reference |
| day07_p1 | retimed | 2.7 +- 0.0 | -64.1% | <0.001 | <0.001 | -109.89 | 16.4 | 549 | 116 | better |
| day07_p1 | rule | 1.0 +- 0.0 | -87.0% | <0.001 | <0.001 | -101.17 | 5.6 | 554 | 212 | better |
