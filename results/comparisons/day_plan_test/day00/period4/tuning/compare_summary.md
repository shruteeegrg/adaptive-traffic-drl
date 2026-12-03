Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p4 | current | 6.3 +- 0.1 |  |  |  |  | 48.4 | 441 | 41 | reference |
| day00_p4 | cycle60 | 2.6 +- 0.1 | -59.2% | <0.001 | <0.001 | -54.29 | 19.4 | 451 | 116 | better |
| day00_p4 | cycle90 | 3.1 +- 0.1 | -50.3% | <0.001 | <0.001 | -50.61 | 23.6 | 449 | 82 | better |
| day00_p4 | cycle120 | 4.5 +- 0.1 | -28.0% | <0.001 | <0.001 | -28.11 | 34.7 | 444 | 59 | small |
| day00_p4 | cycle160 | 5.7 +- 0.1 | -9.0% | <0.001 | <0.001 | -8.94 | 44.0 | 450 | 44 | small |
