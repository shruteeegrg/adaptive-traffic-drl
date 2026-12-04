Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p1 | current | 8.9 +- 0.1 |  |  |  |  | 48.5 | 627 | 41 | reference |
| day06_p1 | cycle90 | 4.6 +- 0.1 | -47.8% | <0.001 | <0.001 | -75.25 | 24.9 | 637 | 78 | better |
| day06_p1 | cycle120 | 5.9 +- 0.1 | -33.6% | <0.001 | <0.001 | -52.19 | 31.9 | 634 | 61 | better |
| day06_p1 | cycle160 | 8.8 +- 0.0 | -1.3% | 0.037 | 0.039 | -2.17 | 47.8 | 628 | 42 | small |
