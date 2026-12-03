Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p2 | current | 6.3 +- 0.0 |  |  |  |  | 50.7 | 421 | 41 | reference |
| day04_p2 | retimed | 2.2 +- 0.0 | -65.9% | <0.001 | <0.001 | -111.96 | 16.8 | 429 | 116 | better |
| day04_p2 | rule | 0.4 +- 0.0 | -93.4% | <0.001 | <0.001 | -165.23 | 2.7 | 432 | 176 | better |
