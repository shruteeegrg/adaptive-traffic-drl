Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p3 | current | 13.0 +- 0.0 |  |  |  |  | 50.3 | 882 | 41 | reference |
| day01_p3 | no_det | 5.0 +- 0.1 | -61.9% | <0.001 | <0.001 | -99.89 | 18.6 | 893 | 116 | better |
