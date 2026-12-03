Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p4 | current | 9.5 +- 0.0 |  |  |  |  | 49.8 | 648 | 41 | reference |
| day04_p4 | retimed | 3.7 +- 0.0 | -61.0% | <0.001 | <0.001 | -101.73 | 18.9 | 661 | 116 | better |
| day04_p4 | rule | 2.1 +- 0.0 | -78.3% | <0.001 | <0.001 | -88.87 | 10.3 | 663 | 209 | better |
