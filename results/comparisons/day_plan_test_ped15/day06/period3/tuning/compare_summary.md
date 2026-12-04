Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p3 | current | 1.1 +- 0.0 |  |  |  |  | 42.6 | 88 | 41 | reference |
| day06_p3 | cycle90 | 0.6 +- 0.0 | -45.1% | <0.001 | <0.001 | -193.46 | 23.0 | 88 | 78 | small |
| day06_p3 | cycle120 | 0.8 +- 0.0 | -29.8% | <0.001 | <0.001 | -21.32 | 29.7 | 88 | 61 | small |
| day06_p3 | cycle160 | 1.1 +- 0.0 | +4.5% | <0.001 | <0.001 | +26.59 | 44.5 | 88 | 45 | small |
