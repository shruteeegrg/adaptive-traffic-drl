Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p3 | current | 29.8 +- 6.5 |  |  |  |  | 64.3 | 1115 | 41 | reference |
| day07_p3 | cycle90 | 12.6 +- 4.3 | -57.7% | <0.001 | <0.001 | -4.97 | 34.7 | 1180 | 82 | better |
| day07_p3 | cycle120 | 11.4 +- 0.3 | -61.9% | 0.003 | 0.003 | -6.37 | 32.2 | 1181 | 61 | better |
| day07_p3 | cycle160 | 15.6 +- 0.2 | -47.7% | 0.006 | 0.006 | -4.90 | 44.2 | 1176 | 44 | better |
