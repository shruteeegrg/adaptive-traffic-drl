Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p3 | current | 3.4 +- 0.0 |  |  |  |  | 52.2 | 224 | 41 | reference |
| day03_p3 | retimed | 1.0 +- 0.0 | -69.6% | <0.001 | <0.001 | -79.44 | 15.4 | 228 | 126 | better |
| day03_p3 | rule | 0.2 +- 0.0 | -94.9% | <0.001 | <0.001 | -126.29 | 2.0 | 234 | 90 | better |
