Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p3 | current | 50.2 +- 1.8 |  |  |  |  | 77.2 | 1144 | 41 | reference |
| day02_p3 | retimed | 10.7 +- 0.4 | -78.6% | <0.001 | <0.001 | -14.25 | 27.9 | 1294 | 82 | better |
| day02_p3 | rule | 8.1 +- 0.2 | -83.8% | <0.001 | <0.001 | -15.51 | 20.8 | 1302 | 99 | better |
