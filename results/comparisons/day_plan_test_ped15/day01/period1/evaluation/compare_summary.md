Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p1 | current | 28.6 +- 0.9 |  |  |  |  | 66.3 | 1088 | 41 | reference |
| day01_p1 | retimed | 10.4 +- 0.0 | -63.7% | <0.001 | <0.001 | -13.03 | 30.4 | 1146 | 61 | better |
| day01_p1 | rule | 8.8 +- 0.1 | -69.2% | <0.001 | <0.001 | -14.06 | 25.6 | 1148 | 80 | better |
