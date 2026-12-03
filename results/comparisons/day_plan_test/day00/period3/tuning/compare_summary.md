Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p3 | current | 2.5 +- 0.1 |  |  |  |  | 48.4 | 174 | 41 | reference |
| day00_p3 | cycle60 | 0.8 +- 0.0 | -66.6% | <0.001 | <0.001 | -53.75 | 15.7 | 178 | 116 | small |
| day00_p3 | cycle90 | 1.3 +- 0.0 | -47.4% | <0.001 | <0.001 | -39.99 | 25.1 | 178 | 82 | small |
| day00_p3 | cycle120 | 1.5 +- 0.0 | -39.0% | <0.001 | <0.001 | -29.47 | 29.3 | 178 | 58 | small |
| day00_p3 | cycle160 | 2.0 +- 0.0 | -20.6% | <0.001 | <0.001 | -14.08 | 38.3 | 182 | 44 | small |
