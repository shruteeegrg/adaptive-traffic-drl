Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p1 | current | 8.9 +- 0.1 |  |  |  |  | 48.5 | 627 | 41 | reference |
| day06_p1 | cycle60 | 3.6 +- 0.0 | -59.6% | <0.001 | <0.001 | -107.86 | 19.1 | 637 | 116 | better |
| day06_p1 | cycle90 | 4.2 +- 0.1 | -52.6% | <0.001 | <0.001 | -83.59 | 22.5 | 640 | 82 | better |
| day06_p1 | cycle120 | 5.9 +- 0.1 | -33.6% | <0.001 | <0.001 | -52.19 | 31.9 | 634 | 61 | better |
| day06_p1 | cycle160 | 8.8 +- 0.0 | -1.3% | 0.037 | 0.039 | -2.17 | 47.8 | 628 | 42 | small |
