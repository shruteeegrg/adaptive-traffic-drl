Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p3 | current | 3.4 +- 0.0 |  |  |  |  | 52.2 | 224 | 41 | reference |
| day03_p3 | retimed | 1.7 +- 0.0 | -50.5% | <0.001 | <0.001 | -49.97 | 25.5 | 229 | 78 | small |
| day03_p3 | rule | 0.6 +- 0.0 | -83.4% | <0.001 | <0.001 | -111.40 | 8.0 | 232 | 87 | better |
