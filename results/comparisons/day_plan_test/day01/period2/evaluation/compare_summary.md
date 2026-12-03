Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p2 | current | 3.5 +- 0.0 |  |  |  |  | 46.8 | 254 | 41 | reference |
| day01_p2 | retimed | 1.3 +- 0.0 | -61.7% | <0.001 | <0.001 | -72.94 | 17.6 | 260 | 116 | better |
| day01_p2 | rule | 0.3 +- 0.0 | -92.6% | <0.001 | <0.001 | -127.60 | 2.8 | 261 | 105 | better |
