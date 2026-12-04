Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p4 | current | 5.9 +- 0.2 |  |  |  |  | 47.3 | 421 | 41 | reference |
| day01_p4 | cycle60 | 2.3 +- 0.1 | -61.0% | <0.001 | <0.001 | -40.70 | 18.0 | 427 | 116 | better |
| day01_p4 | cycle90 | 3.1 +- 0.1 | -47.4% | <0.001 | <0.001 | -30.40 | 24.6 | 428 | 82 | better |
| day01_p4 | cycle120 | 4.4 +- 0.1 | -25.6% | <0.001 | <0.001 | -17.01 | 35.2 | 424 | 59 | small |
| day01_p4 | cycle160 | 5.9 +- 0.1 | -0.4% | 0.731 | 0.602 | -0.26 | 47.2 | 426 | 44 | tie |
