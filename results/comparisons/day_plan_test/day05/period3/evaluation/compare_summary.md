Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p3 | current | 49.7 +- 1.2 |  |  |  |  | 72.2 | 1521 | 41 | reference |
| day05_p3 | retimed | 34.3 +- 1.3 | -31.0% | <0.001 | <0.001 | -5.84 | 64.4 | 1578 | 44 | better |
| day05_p3 | rule | 27.3 +- 1.0 | -45.1% | <0.001 | <0.001 | -9.84 | 53.7 | 1602 | 51 | better |
