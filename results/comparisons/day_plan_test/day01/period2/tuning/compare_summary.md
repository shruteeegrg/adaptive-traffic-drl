Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p2 | current | 3.5 +- 0.1 |  |  |  |  | 47.1 | 254 | 41 | reference |
| day01_p2 | cycle60 | 1.3 +- 0.0 | -61.7% | <0.001 | <0.001 | -65.06 | 17.6 | 260 | 116 | better |
| day01_p2 | cycle90 | 1.6 +- 0.0 | -55.8% | <0.001 | <0.001 | -59.87 | 20.5 | 257 | 83 | small |
| day01_p2 | cycle120 | 2.1 +- 0.1 | -39.3% | <0.001 | <0.001 | -35.13 | 28.4 | 258 | 61 | small |
| day01_p2 | cycle160 | 3.1 +- 0.0 | -11.6% | <0.001 | <0.001 | -12.74 | 41.5 | 254 | 45 | small |
