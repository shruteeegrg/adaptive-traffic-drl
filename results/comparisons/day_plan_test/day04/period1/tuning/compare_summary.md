Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p1 | current | 3.9 +- 0.1 |  |  |  |  | 45.5 | 294 | 41 | reference |
| day04_p1 | cycle60 | 1.5 +- 0.0 | -62.5% | <0.001 | <0.001 | -89.74 | 16.7 | 301 | 116 | better |
| day04_p1 | cycle90 | 1.8 +- 0.0 | -53.4% | <0.001 | <0.001 | -66.43 | 20.8 | 302 | 82 | better |
| day04_p1 | cycle120 | 2.5 +- 0.1 | -35.5% | <0.001 | <0.001 | -29.52 | 29.2 | 298 | 58 | small |
| day04_p1 | cycle160 | 3.5 +- 0.1 | -10.8% | <0.001 | <0.001 | -8.71 | 40.6 | 299 | 44 | small |
