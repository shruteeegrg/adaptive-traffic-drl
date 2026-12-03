Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p3 | current | 29.1 +- 1.1 |  |  |  |  | 65.5 | 1119 | 41 | reference |
| day07_p3 | retimed | 11.2 +- 0.1 | -61.5% | <0.001 | <0.001 | -10.59 | 31.8 | 1181 | 61 | better |
| day07_p3 | rule | 9.0 +- 0.1 | -69.0% | <0.001 | <0.001 | -11.82 | 25.3 | 1191 | 80 | better |
