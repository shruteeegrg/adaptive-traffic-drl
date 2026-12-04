Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p1 | current | 4.9 +- 0.0 |  |  |  |  | 52.7 | 321 | 41 | reference |
| day05_p1 | retimed | 1.8 +- 0.0 | -64.3% | <0.001 | <0.001 | -109.46 | 18.3 | 325 | 116 | better |
| day05_p1 | rule | 0.4 +- 0.0 | -92.0% | <0.001 | <0.001 | -147.19 | 3.6 | 330 | 133 | better |
