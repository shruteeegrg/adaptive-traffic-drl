Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p4 | current | 3.1 +- 0.0 |  |  |  |  | 46.7 | 224 | 41 | reference |
| day05_p4 | retimed | 1.7 +- 0.0 | -44.4% | <0.001 | <0.001 | -65.93 | 25.6 | 226 | 82 | small |
| day05_p4 | rule | 0.5 +- 0.0 | -82.7% | <0.001 | <0.001 | -149.05 | 7.5 | 232 | 90 | better |
