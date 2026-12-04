Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p1 | current | 3.9 +- 0.0 |  |  |  |  | 45.5 | 294 | 41 | reference |
| day04_p1 | retimed | 1.5 +- 0.0 | -62.3% | <0.001 | <0.001 | -93.78 | 16.8 | 301 | 116 | better |
| day04_p1 | rule | 0.2 +- 0.0 | -94.3% | <0.001 | <0.001 | -162.39 | 2.0 | 303 | 119 | better |
