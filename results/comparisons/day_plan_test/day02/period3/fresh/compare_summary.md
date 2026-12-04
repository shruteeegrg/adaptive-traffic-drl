Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p3 | current | 50.1 +- 1.4 |  |  |  |  | 76.7 | 1143 | 41 | reference |
| day02_p3 | no_det | 11.1 +- 0.6 | -77.8% | <0.001 | <0.001 | -17.58 | 28.8 | 1293 | 82 | better |
| day02_p3 | with_det | 8.4 +- 0.2 | -83.3% | <0.001 | <0.001 | -20.12 | 21.5 | 1302 | 97 | better |
