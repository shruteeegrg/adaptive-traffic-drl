Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p1 | current | 3.9 +- 0.1 |  |  |  |  | 45.5 | 294 | 41 | reference |
| day04_p1 | cycle90 | 2.1 +- 0.1 | -47.0% | <0.001 | <0.001 | -53.62 | 23.8 | 297 | 78 | small |
| day04_p1 | cycle120 | 2.8 +- 0.0 | -27.9% | <0.001 | <0.001 | -42.83 | 32.6 | 296 | 61 | small |
| day04_p1 | cycle160 | 3.5 +- 0.1 | -10.8% | <0.001 | <0.001 | -8.71 | 40.6 | 299 | 44 | small |
