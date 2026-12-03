Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p1 | current | 4.9 +- 0.0 |  |  |  |  | 52.5 | 321 | 41 | reference |
| day05_p1 | no_det | 1.8 +- 0.0 | -64.3% | <0.001 | <0.001 | -148.24 | 18.3 | 325 | 116 | better |
