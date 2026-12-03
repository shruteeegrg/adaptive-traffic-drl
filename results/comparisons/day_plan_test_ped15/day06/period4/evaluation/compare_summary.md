Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p4 | current | 23.2 +- 0.5 |  |  |  |  | 55.3 | 1347 | 41 | reference |
| day06_p4 | retimed | 16.4 +- 1.1 | -29.5% | <0.001 | <0.001 | -3.89 | 39.9 | 1348 | 82 | better |
| day06_p4 | rule | 11.4 +- 0.2 | -51.0% | <0.001 | <0.001 | -14.11 | 27.7 | 1371 | 78 | better |
