Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p1 | current | 8.9 +- 0.0 |  |  |  |  | 48.4 | 627 | 41 | reference |
| day06_p1 | retimed | 3.6 +- 0.0 | -59.4% | <0.001 | <0.001 | -84.65 | 19.2 | 637 | 116 | better |
| day06_p1 | rule | 1.7 +- 0.0 | -80.6% | <0.001 | <0.001 | -91.34 | 8.7 | 643 | 210 | better |
