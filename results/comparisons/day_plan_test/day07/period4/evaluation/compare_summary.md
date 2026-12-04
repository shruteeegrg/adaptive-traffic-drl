Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p4 | current | 4.8 +- 0.0 |  |  |  |  | 49.2 | 331 | 41 | reference |
| day07_p4 | retimed | 1.8 +- 0.0 | -61.7% | <0.001 | <0.001 | -72.99 | 18.5 | 339 | 116 | better |
| day07_p4 | rule | 0.3 +- 0.0 | -93.2% | <0.001 | <0.001 | -108.18 | 2.8 | 342 | 141 | better |
