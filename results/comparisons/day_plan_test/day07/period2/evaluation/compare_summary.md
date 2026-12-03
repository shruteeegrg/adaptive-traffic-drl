Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p2 | current | 9.1 +- 0.0 |  |  |  |  | 48.5 | 631 | 41 | reference |
| day07_p2 | retimed | 3.2 +- 0.0 | -64.9% | <0.001 | <0.001 | -115.67 | 16.5 | 649 | 116 | better |
| day07_p2 | rule | 1.5 +- 0.0 | -83.4% | <0.001 | <0.001 | -119.62 | 7.3 | 651 | 206 | better |
