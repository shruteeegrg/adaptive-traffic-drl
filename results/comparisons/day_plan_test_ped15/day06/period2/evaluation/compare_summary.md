Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p2 | current | 2.5 +- 0.0 |  |  |  |  | 50.8 | 170 | 41 | reference |
| day06_p2 | retimed | 1.3 +- 0.0 | -49.7% | <0.001 | <0.001 | -252.15 | 25.2 | 172 | 78 | small |
| day06_p2 | rule | 0.2 +- 0.0 | -90.5% | <0.001 | <0.001 | -569.71 | 4.2 | 175 | 66 | better |
