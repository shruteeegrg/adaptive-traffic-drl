Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p2 | current | 5.3 +- 0.1 |  |  |  |  | 48.1 | 375 | 41 | reference |
| day05_p2 | cycle60 | 1.8 +- 0.0 | -66.7% | <0.001 | <0.001 | -107.50 | 15.5 | 385 | 116 | better |
| day05_p2 | cycle90 | 2.7 +- 0.1 | -48.3% | <0.001 | <0.001 | -59.58 | 24.5 | 381 | 78 | better |
| day05_p2 | cycle120 | 2.8 +- 0.0 | -47.5% | <0.001 | <0.001 | -78.42 | 24.8 | 383 | 58 | better |
| day05_p2 | cycle160 | 4.5 +- 0.1 | -15.4% | <0.001 | <0.001 | -19.38 | 40.5 | 380 | 42 | small |
