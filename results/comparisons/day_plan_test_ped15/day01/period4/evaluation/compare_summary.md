Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p4 | current | 5.9 +- 0.0 |  |  |  |  | 47.4 | 421 | 41 | reference |
| day01_p4 | retimed | 3.1 +- 0.0 | -47.6% | <0.001 | <0.001 | -41.31 | 24.5 | 428 | 82 | better |
| day01_p4 | rule | 2.2 +- 0.0 | -62.1% | <0.001 | <0.001 | -57.21 | 17.6 | 431 | 98 | better |
