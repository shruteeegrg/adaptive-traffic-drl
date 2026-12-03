Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p4 | current | 3.1 +- 0.0 |  |  |  |  | 46.7 | 224 | 41 | reference |
| day05_p4 | retimed | 1.1 +- 0.0 | -64.3% | <0.001 | <0.001 | -83.70 | 16.2 | 227 | 126 | small |
| day05_p4 | rule | 0.2 +- 0.0 | -94.5% | <0.001 | <0.001 | -166.91 | 1.9 | 233 | 92 | better |
