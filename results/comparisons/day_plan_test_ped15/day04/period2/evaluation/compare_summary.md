Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p2 | current | 6.3 +- 0.0 |  |  |  |  | 50.7 | 421 | 41 | reference |
| day04_p2 | retimed | 3.0 +- 0.0 | -52.5% | <0.001 | <0.001 | -76.15 | 23.7 | 423 | 78 | better |
| day04_p2 | rule | 2.4 +- 0.0 | -61.4% | <0.001 | <0.001 | -80.55 | 19.1 | 426 | 99 | better |
