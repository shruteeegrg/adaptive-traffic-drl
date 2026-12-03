Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p1 | current | 8.9 +- 0.0 |  |  |  |  | 48.4 | 627 | 41 | reference |
| day06_p1 | retimed | 4.7 +- 0.0 | -47.3% | <0.001 | <0.001 | -73.37 | 25.1 | 637 | 78 | better |
| day06_p1 | rule | 3.8 +- 0.0 | -57.4% | <0.001 | <0.001 | -84.55 | 20.1 | 639 | 99 | better |
