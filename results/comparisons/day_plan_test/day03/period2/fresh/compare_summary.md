Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p2 | current | 12.6 +- 0.0 |  |  |  |  | 48.8 | 877 | 41 | reference |
| day03_p2 | no_det | 5.3 +- 0.1 | -58.3% | <0.001 | <0.001 | -61.83 | 19.9 | 894 | 116 | better |
