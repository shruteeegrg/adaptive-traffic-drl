Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p1 | current | 25.0 +- 0.8 |  |  |  |  | 60.9 | 1240 | 41 | reference |
| day03_p1 | no_det | 10.8 +- 0.1 | -57.0% | <0.001 | <0.001 | -11.67 | 28.2 | 1278 | 78 | better |
| day03_p1 | with_det | 8.4 +- 0.2 | -66.6% | <0.001 | <0.001 | -13.30 | 21.7 | 1287 | 97 | better |
