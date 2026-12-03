Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p2 | current | 3.5 +- 0.0 |  |  |  |  | 46.8 | 254 | 41 | reference |
| day01_p2 | retimed | 1.9 +- 0.0 | -45.4% | <0.001 | <0.001 | -58.72 | 25.3 | 257 | 78 | small |
| day01_p2 | rule | 1.0 +- 0.0 | -70.1% | <0.001 | <0.001 | -91.78 | 13.5 | 260 | 94 | better |
