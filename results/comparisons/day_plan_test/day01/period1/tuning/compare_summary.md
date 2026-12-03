Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p1 | current | 28.8 +- 6.8 |  |  |  |  | 66.9 | 1090 | 41 | reference |
| day01_p1 | cycle60 | 19.8 +- 9.4 | -31.1% | 0.054 | 0.005 | -1.73 | 44.4 | 1099 | 116 | tie |
| day01_p1 | cycle90 | 8.4 +- 0.5 | -70.7% | 0.002 | 0.003 | -6.72 | 24.4 | 1151 | 83 | better |
| day01_p1 | cycle120 | 11.0 +- 0.3 | -61.9% | 0.004 | 0.004 | -5.89 | 32.1 | 1138 | 59 | better |
| day01_p1 | cycle160 | 14.4 +- 0.2 | -50.0% | 0.007 | 0.006 | -4.76 | 42.0 | 1135 | 44 | better |
