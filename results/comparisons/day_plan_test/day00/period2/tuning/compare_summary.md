Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p2 | current | 7.3 +- 0.2 |  |  |  |  | 50.5 | 496 | 41 | reference |
| day00_p2 | cycle60 | 2.3 +- 0.1 | -68.2% | <0.001 | <0.001 | -64.58 | 15.4 | 508 | 116 | better |
| day00_p2 | cycle90 | 2.9 +- 0.1 | -59.8% | <0.001 | <0.001 | -47.24 | 19.8 | 503 | 78 | better |
| day00_p2 | cycle120 | 4.1 +- 0.1 | -43.9% | <0.001 | <0.001 | -37.58 | 28.0 | 505 | 61 | better |
| day00_p2 | cycle160 | 5.2 +- 0.1 | -28.4% | <0.001 | <0.001 | -24.51 | 35.9 | 498 | 45 | better |
