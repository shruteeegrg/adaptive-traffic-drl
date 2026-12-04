Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p2 | current | 9.1 +- 0.0 |  |  |  |  | 48.5 | 631 | 41 | reference |
| day07_p2 | retimed | 4.7 +- 0.0 | -48.6% | <0.001 | <0.001 | -82.03 | 24.5 | 645 | 78 | better |
| day07_p2 | rule | 3.7 +- 0.0 | -59.5% | <0.001 | <0.001 | -90.42 | 19.1 | 646 | 98 | better |
