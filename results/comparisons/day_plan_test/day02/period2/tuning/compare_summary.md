Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p2 | current | 14.6 +- 0.2 |  |  |  |  | 53.5 | 930 | 41 | reference |
| day02_p2 | cycle60 | 5.7 +- 0.4 | -61.1% | <0.001 | <0.001 | -43.24 | 20.3 | 946 | 116 | better |
| day02_p2 | cycle90 | 7.1 +- 0.1 | -51.2% | <0.001 | <0.001 | -83.29 | 25.6 | 938 | 82 | better |
| day02_p2 | cycle120 | 9.3 +- 0.1 | -36.6% | <0.001 | <0.001 | -57.97 | 33.6 | 937 | 59 | better |
| day02_p2 | cycle160 | 12.6 +- 0.1 | -13.7% | <0.001 | <0.001 | -20.87 | 46.1 | 925 | 44 | better |
