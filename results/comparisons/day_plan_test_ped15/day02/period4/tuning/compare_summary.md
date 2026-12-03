Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day02_p4 | current | 9.5 +- 0.1 |  |  |  |  | 48.5 | 667 | 41 | reference |
| day02_p4 | cycle90 | 4.9 +- 0.0 | -48.1% | <0.001 | <0.001 | -128.47 | 24.8 | 673 | 78 | better |
| day02_p4 | cycle120 | 5.8 +- 0.0 | -39.0% | <0.001 | <0.001 | -99.91 | 29.2 | 668 | 59 | better |
| day02_p4 | cycle160 | 8.3 +- 0.1 | -12.0% | <0.001 | <0.001 | -24.23 | 42.6 | 666 | 44 | small |
