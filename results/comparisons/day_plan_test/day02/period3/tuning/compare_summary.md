Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p3 | current | 51.6 +- 9.3 |  |  |  |  | 76.2 | 1137 | 41 | reference |
| day02_p3 | cycle60 | 46.4 +- 6.6 | -10.0% | 0.207 | 0.009 | -1.01 | 60.1 | 1129 | 116 | tie |
| day02_p3 | cycle90 | 11.1 +- 1.9 | -78.4% | <0.001 | <0.001 | -9.55 | 28.9 | 1292 | 82 | better |
| day02_p3 | cycle120 | 13.0 +- 0.4 | -74.7% | <0.001 | <0.001 | -9.28 | 33.8 | 1297 | 58 | better |
| day02_p3 | cycle160 | 18.5 +- 2.2 | -64.1% | 0.001 | <0.001 | -7.76 | 47.5 | 1280 | 44 | better |
