Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p4 | current | 3.1 +- 0.0 |  |  |  |  | 46.6 | 224 | 41 | reference |
| day05_p4 | cycle60 | 1.1 +- 0.0 | -64.1% | <0.001 | <0.001 | -300.51 | 16.3 | 227 | 126 | small |
| day05_p4 | cycle90 | 1.7 +- 0.0 | -44.7% | <0.001 | <0.001 | -108.44 | 25.5 | 226 | 82 | small |
| day05_p4 | cycle120 | 2.0 +- 0.0 | -35.5% | <0.001 | <0.001 | -180.73 | 29.8 | 227 | 59 | small |
| day05_p4 | cycle160 | 2.8 +- 0.0 | -7.3% | <0.001 | <0.001 | -37.00 | 43.0 | 225 | 44 | small |
