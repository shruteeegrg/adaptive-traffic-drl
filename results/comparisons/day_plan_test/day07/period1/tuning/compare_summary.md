Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p1 | current | 7.5 +- 0.1 |  |  |  |  | 47.5 | 544 | 41 | reference |
| day07_p1 | cycle60 | 2.7 +- 0.1 | -64.2% | <0.001 | <0.001 | -80.02 | 16.4 | 549 | 116 | better |
| day07_p1 | cycle90 | 3.6 +- 0.1 | -52.0% | <0.001 | <0.001 | -66.40 | 22.4 | 547 | 78 | better |
| day07_p1 | cycle120 | 5.2 +- 0.1 | -30.7% | <0.001 | <0.001 | -30.02 | 32.6 | 546 | 57 | better |
| day07_p1 | cycle160 | 6.5 +- 0.0 | -13.2% | <0.001 | <0.001 | -16.93 | 41.0 | 542 | 45 | small |
