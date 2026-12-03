Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p3 | current | 50.2 +- 1.8 |  |  |  |  | 77.2 | 1144 | 41 | reference |
| day02_p3 | retimed | 13.1 +- 0.1 | -73.9% | <0.001 | <0.001 | -13.75 | 34.1 | 1293 | 61 | better |
| day02_p3 | rule | 10.8 +- 0.1 | -78.4% | <0.001 | <0.001 | -14.57 | 28.1 | 1295 | 71 | better |
