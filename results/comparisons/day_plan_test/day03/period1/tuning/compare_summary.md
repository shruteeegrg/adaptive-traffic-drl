Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p1 | current | 27.2 +- 4.7 |  |  |  |  | 63.5 | 1234 | 41 | reference |
| day03_p1 | cycle60 | 21.8 +- 12.0 | -19.7% | 0.259 | 0.157 | -0.93 | 47.9 | 1230 | 116 | tie |
| day03_p1 | cycle90 | 10.8 +- 0.5 | -60.2% | 0.001 | 0.001 | -7.78 | 28.4 | 1279 | 78 | better |
| day03_p1 | cycle120 | 13.1 +- 0.3 | -51.7% | 0.002 | 0.002 | -6.72 | 34.6 | 1274 | 59 | better |
| day03_p1 | cycle160 | 17.9 +- 0.2 | -34.0% | 0.008 | 0.007 | -4.42 | 46.9 | 1264 | 44 | better |
