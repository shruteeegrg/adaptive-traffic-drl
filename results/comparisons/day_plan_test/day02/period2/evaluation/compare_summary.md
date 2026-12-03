Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p2 | current | 14.7 +- 0.0 |  |  |  |  | 53.6 | 929 | 41 | reference |
| day02_p2 | retimed | 5.6 +- 0.1 | -62.0% | <0.001 | <0.001 | -78.10 | 19.8 | 946 | 116 | better |
| day02_p2 | rule | 4.0 +- 0.1 | -72.9% | <0.001 | <0.001 | -109.93 | 13.8 | 948 | 176 | better |
