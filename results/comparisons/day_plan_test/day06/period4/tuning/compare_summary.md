Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p4 | current | 22.3 +- 1.4 |  |  |  |  | 54.0 | 1350 | 41 | reference |
| day06_p4 | cycle60 | 29.5 +- 10.4 | +32.3% | 0.114 | 0.094 | +1.54 | 61.7 | 1284 | 116 | tie |
| day06_p4 | cycle90 | 18.5 +- 5.5 | -17.1% | 0.113 | 0.089 | -1.51 | 44.2 | 1347 | 82 | tie |
| day06_p4 | cycle120 | 18.7 +- 3.8 | -16.1% | 0.052 | 0.019 | -1.97 | 45.8 | 1354 | 58 | tie |
| day06_p4 | cycle160 | 19.9 +- 0.2 | -11.0% | 0.011 | 0.010 | -3.86 | 48.9 | 1354 | 44 | better |
