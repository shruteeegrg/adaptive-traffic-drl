Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p4 | current | 23.5 +- 0.7 |  |  |  |  | 55.7 | 1345 | 41 | reference |
| day06_p4 | no_det | 16.1 +- 1.0 | -31.6% | <0.001 | <0.001 | -4.04 | 39.1 | 1345 | 82 | better |
| day06_p4 | with_det | 11.1 +- 0.3 | -52.6% | <0.001 | <0.001 | -10.50 | 27.2 | 1370 | 82 | better |
