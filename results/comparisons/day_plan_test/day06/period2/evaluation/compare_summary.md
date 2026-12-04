Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p2 | current | 2.5 +- 0.0 |  |  |  |  | 50.8 | 170 | 41 | reference |
| day06_p2 | retimed | 0.8 +- 0.0 | -66.0% | <0.001 | <0.001 | -148.37 | 16.7 | 175 | 115 | small |
| day06_p2 | rule | 0.1 +- 0.0 | -94.7% | <0.001 | <0.001 | -384.25 | 2.0 | 175 | 69 | better |
