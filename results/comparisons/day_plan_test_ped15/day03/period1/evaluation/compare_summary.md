Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p1 | current | 24.6 +- 0.9 |  |  |  |  | 60.3 | 1242 | 41 | reference |
| day03_p1 | retimed | 10.7 +- 0.1 | -56.5% | <0.001 | <0.001 | -9.94 | 28.1 | 1279 | 78 | better |
| day03_p1 | rule | 10.0 +- 0.1 | -59.5% | <0.001 | <0.001 | -10.42 | 26.1 | 1282 | 81 | better |
