Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 50000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p3 | current | 3.4 +- 0.0 |  |  |  |  | 52.3 | 224 | 41 | reference |
| day03_p3 | with_det | 0.6 +- 0.0 | -83.4% | <0.001 | <0.001 | -126.49 | 8.0 | 232 | 87 | better |
