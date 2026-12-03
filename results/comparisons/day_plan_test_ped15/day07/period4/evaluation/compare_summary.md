Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p4 | current | 4.8 +- 0.0 |  |  |  |  | 49.2 | 331 | 41 | reference |
| day07_p4 | retimed | 2.5 +- 0.0 | -48.5% | <0.001 | <0.001 | -51.11 | 25.1 | 339 | 78 | better |
| day07_p4 | rule | 2.1 +- 0.0 | -56.9% | <0.001 | <0.001 | -48.84 | 20.9 | 337 | 99 | better |
