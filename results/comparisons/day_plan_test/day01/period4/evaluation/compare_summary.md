Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p4 | current | 5.9 +- 0.0 |  |  |  |  | 47.4 | 421 | 41 | reference |
| day01_p4 | retimed | 2.3 +- 0.0 | -61.8% | <0.001 | <0.001 | -54.14 | 17.7 | 427 | 116 | better |
| day01_p4 | rule | 0.5 +- 0.0 | -92.3% | <0.001 | <0.001 | -86.37 | 3.0 | 436 | 177 | better |
