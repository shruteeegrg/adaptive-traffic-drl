Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p1 | current | 6.5 +- 0.1 |  |  |  |  | 47.1 | 475 | 41 | reference |
| day00_p1 | cycle60 | 2.6 +- 0.1 | -59.5% | <0.001 | <0.001 | -62.19 | 18.6 | 483 | 116 | better |
| day00_p1 | cycle90 | 3.3 +- 0.1 | -49.5% | <0.001 | <0.001 | -42.64 | 23.4 | 479 | 78 | better |
| day00_p1 | cycle120 | 4.4 +- 0.0 | -32.7% | <0.001 | <0.001 | -35.41 | 31.4 | 481 | 59 | better |
| day00_p1 | cycle160 | 5.7 +- 0.1 | -12.8% | <0.001 | <0.001 | -12.20 | 41.0 | 479 | 44 | small |
