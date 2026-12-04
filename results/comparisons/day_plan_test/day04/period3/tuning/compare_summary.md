Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p3 | current | 15.6 +- 0.1 |  |  |  |  | 50.7 | 1044 | 41 | reference |
| day04_p3 | cycle60 | 8.7 +- 3.3 | -44.1% | 0.007 | 0.007 | -4.71 | 27.9 | 1059 | 126 | better |
| day04_p3 | cycle90 | 8.4 +- 0.1 | -46.0% | <0.001 | <0.001 | -214.67 | 27.0 | 1054 | 78 | better |
| day04_p3 | cycle120 | 11.1 +- 0.2 | -28.8% | <0.001 | <0.001 | -48.96 | 35.8 | 1052 | 59 | better |
| day04_p3 | cycle160 | 14.3 +- 0.1 | -8.5% | <0.001 | <0.001 | -34.64 | 46.2 | 1045 | 44 | small |
