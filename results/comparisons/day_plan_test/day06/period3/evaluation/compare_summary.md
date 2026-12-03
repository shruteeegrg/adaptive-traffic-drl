Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p3 | current | 1.1 +- 0.0 |  |  |  |  | 42.7 | 88 | 41 | reference |
| day06_p3 | retimed | 0.4 +- 0.0 | -63.9% | <0.001 | <0.001 | -97.41 | 14.8 | 91 | 115 | small |
| day06_p3 | rule | 0.1 +- 0.0 | -88.6% | <0.001 | <0.001 | -151.10 | 4.1 | 91 | 34 | small |
