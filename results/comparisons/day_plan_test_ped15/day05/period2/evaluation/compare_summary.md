Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p2 | current | 5.3 +- 0.0 |  |  |  |  | 48.2 | 375 | 41 | reference |
| day05_p2 | retimed | 2.8 +- 0.0 | -47.3% | <0.001 | <0.001 | -80.14 | 24.9 | 383 | 58 | better |
| day05_p2 | rule | 1.7 +- 0.0 | -68.8% | <0.001 | <0.001 | -74.74 | 14.5 | 385 | 98 | better |
