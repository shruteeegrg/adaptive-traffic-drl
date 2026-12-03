Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p1 | current | 10.7 +- 0.1 |  |  |  |  | 54.3 | 671 | 41 | reference |
| day02_p1 | cycle60 | 3.7 +- 0.1 | -65.5% | <0.001 | <0.001 | -148.97 | 18.2 | 689 | 116 | better |
| day02_p1 | cycle90 | 5.0 +- 0.1 | -53.0% | <0.001 | <0.001 | -107.64 | 25.0 | 685 | 78 | better |
| day02_p1 | cycle120 | 6.3 +- 0.1 | -41.1% | <0.001 | <0.001 | -71.39 | 31.6 | 679 | 59 | better |
| day02_p1 | cycle160 | 9.1 +- 0.1 | -14.9% | <0.001 | <0.001 | -27.83 | 45.9 | 676 | 44 | small |
