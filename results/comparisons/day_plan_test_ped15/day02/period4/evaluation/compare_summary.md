Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p4 | current | 9.5 +- 0.0 |  |  |  |  | 48.9 | 667 | 41 | reference |
| day02_p4 | retimed | 4.9 +- 0.0 | -48.7% | <0.001 | <0.001 | -86.97 | 24.7 | 673 | 78 | better |
| day02_p4 | rule | 4.0 +- 0.0 | -57.8% | <0.001 | <0.001 | -63.76 | 20.1 | 677 | 98 | better |
