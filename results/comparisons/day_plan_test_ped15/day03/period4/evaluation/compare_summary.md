Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p4 | current | 6.9 +- 0.0 |  |  |  |  | 50.0 | 473 | 41 | reference |
| day03_p4 | retimed | 3.5 +- 0.0 | -48.8% | <0.001 | <0.001 | -82.24 | 25.3 | 475 | 78 | better |
| day03_p4 | rule | 2.7 +- 0.0 | -60.3% | <0.001 | <0.001 | -87.63 | 19.5 | 478 | 99 | better |
