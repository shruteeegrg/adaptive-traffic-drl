Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p2 | current | 7.3 +- 0.2 |  |  |  |  | 50.5 | 496 | 41 | reference |
| day00_p2 | cycle90 | 3.1 +- 0.0 | -58.3% | <0.001 | <0.001 | -57.76 | 20.5 | 503 | 78 | better |
| day00_p2 | cycle120 | 4.4 +- 0.1 | -40.2% | <0.001 | <0.001 | -36.09 | 29.9 | 503 | 59 | better |
| day00_p2 | cycle160 | 5.2 +- 0.1 | -28.4% | <0.001 | <0.001 | -24.51 | 35.9 | 498 | 45 | better |
