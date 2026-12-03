Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p3 | current | 15.6 +- 0.0 |  |  |  |  | 50.7 | 1043 | 41 | reference |
| day04_p3 | retimed | 8.4 +- 0.0 | -46.1% | <0.001 | <0.001 | -88.14 | 26.9 | 1054 | 78 | better |
| day04_p3 | rule | 5.2 +- 0.1 | -66.8% | <0.001 | <0.001 | -52.74 | 16.2 | 1066 | 155 | better |
