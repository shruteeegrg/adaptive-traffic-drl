Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p1 | current | 28.8 +- 6.8 |  |  |  |  | 66.9 | 1090 | 41 | reference |
| day01_p1 | cycle90 | 12.9 +- 3.5 | -55.0% | 0.002 | 0.006 | -4.65 | 36.1 | 1135 | 82 | better |
| day01_p1 | cycle120 | 10.4 +- 0.1 | -63.9% | 0.003 | 0.003 | -6.09 | 30.3 | 1148 | 61 | better |
| day01_p1 | cycle160 | 14.4 +- 0.2 | -50.0% | 0.007 | 0.006 | -4.76 | 42.0 | 1135 | 44 | better |
