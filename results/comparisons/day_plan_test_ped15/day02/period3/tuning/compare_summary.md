Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p3 | current | 51.6 +- 9.3 |  |  |  |  | 76.2 | 1137 | 41 | reference |
| day02_p3 | cycle90 | 20.3 +- 6.2 | -60.6% | <0.001 | <0.001 | -6.28 | 43.9 | 1251 | 78 | better |
| day02_p3 | cycle120 | 13.2 +- 0.3 | -74.5% | <0.001 | <0.001 | -9.26 | 34.3 | 1292 | 61 | better |
| day02_p3 | cycle160 | 18.5 +- 2.2 | -64.1% | 0.001 | <0.001 | -7.76 | 47.5 | 1280 | 44 | better |
