Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p3 | current | 13.1 +- 0.1 |  |  |  |  | 50.3 | 883 | 41 | reference |
| day01_p3 | cycle60 | 5.0 +- 0.3 | -62.1% | <0.001 | <0.001 | -58.05 | 18.6 | 894 | 116 | better |
| day01_p3 | cycle90 | 7.3 +- 0.1 | -44.4% | <0.001 | <0.001 | -119.30 | 27.7 | 886 | 78 | better |
| day01_p3 | cycle120 | 8.8 +- 0.0 | -32.6% | <0.001 | <0.001 | -151.27 | 33.6 | 887 | 59 | better |
| day01_p3 | cycle160 | 11.5 +- 0.1 | -11.8% | <0.001 | <0.001 | -23.54 | 44.3 | 878 | 44 | small |
