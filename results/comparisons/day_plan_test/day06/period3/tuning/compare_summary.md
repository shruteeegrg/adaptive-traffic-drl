Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p3 | current | 1.1 +- 0.0 |  |  |  |  | 42.6 | 88 | 41 | reference |
| day06_p3 | cycle60 | 0.4 +- 0.0 | -64.0% | <0.001 | <0.001 | -324.31 | 14.7 | 91 | 115 | small |
| day06_p3 | cycle90 | 0.6 +- 0.0 | -46.3% | <0.001 | <0.001 | -187.51 | 22.5 | 89 | 82 | small |
| day06_p3 | cycle120 | 0.7 +- 0.0 | -31.0% | <0.001 | <0.001 | -179.77 | 28.9 | 91 | 58 | small |
| day06_p3 | cycle160 | 1.1 +- 0.0 | +4.5% | <0.001 | <0.001 | +26.59 | 44.5 | 88 | 45 | small |
