Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p4 | current | 6.9 +- 0.0 |  |  |  |  | 50.0 | 473 | 41 | reference |
| day03_p4 | retimed | 2.5 +- 0.0 | -64.2% | <0.001 | <0.001 | -146.83 | 17.5 | 475 | 116 | better |
| day03_p4 | rule | 0.5 +- 0.0 | -92.5% | <0.001 | <0.001 | -139.50 | 3.1 | 480 | 194 | better |
