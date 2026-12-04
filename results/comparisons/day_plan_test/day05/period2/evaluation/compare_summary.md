Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p2 | current | 5.3 +- 0.0 |  |  |  |  | 48.2 | 375 | 41 | reference |
| day05_p2 | retimed | 1.8 +- 0.0 | -66.9% | <0.001 | <0.001 | -104.33 | 15.4 | 385 | 116 | better |
| day05_p2 | rule | 0.3 +- 0.0 | -94.0% | <0.001 | <0.001 | -151.89 | 2.3 | 387 | 156 | better |
