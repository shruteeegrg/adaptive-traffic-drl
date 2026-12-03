Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p1 | current | 10.7 +- 0.0 |  |  |  |  | 54.2 | 671 | 41 | reference |
| day02_p1 | retimed | 5.1 +- 0.0 | -52.5% | <0.001 | <0.001 | -141.71 | 25.2 | 685 | 78 | better |
| day02_p1 | rule | 3.9 +- 0.0 | -63.1% | <0.001 | <0.001 | -104.09 | 19.5 | 688 | 95 | better |
