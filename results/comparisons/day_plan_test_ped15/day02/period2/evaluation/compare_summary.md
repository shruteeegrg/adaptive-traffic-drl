Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p2 | current | 14.7 +- 0.0 |  |  |  |  | 53.6 | 929 | 41 | reference |
| day02_p2 | retimed | 7.1 +- 0.0 | -51.9% | <0.001 | <0.001 | -97.24 | 25.3 | 938 | 82 | better |
| day02_p2 | rule | 5.8 +- 0.0 | -60.3% | <0.001 | <0.001 | -114.16 | 20.7 | 944 | 95 | better |
