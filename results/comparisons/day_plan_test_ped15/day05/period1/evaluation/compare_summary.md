Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p1 | current | 4.9 +- 0.0 |  |  |  |  | 52.7 | 321 | 41 | reference |
| day05_p1 | retimed | 2.4 +- 0.0 | -50.2% | <0.001 | <0.001 | -68.04 | 25.9 | 325 | 78 | better |
| day05_p1 | rule | 1.4 +- 0.0 | -71.3% | <0.001 | <0.001 | -113.22 | 14.6 | 328 | 99 | better |
