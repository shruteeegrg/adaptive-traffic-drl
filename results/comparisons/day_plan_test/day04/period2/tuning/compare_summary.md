Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p2 | current | 6.4 +- 0.1 |  |  |  |  | 50.9 | 421 | 41 | reference |
| day04_p2 | cycle60 | 2.2 +- 0.0 | -65.4% | <0.001 | <0.001 | -121.08 | 17.1 | 429 | 116 | better |
| day04_p2 | cycle90 | 3.2 +- 0.0 | -50.5% | <0.001 | <0.001 | -106.50 | 24.9 | 427 | 83 | better |
| day04_p2 | cycle120 | 3.8 +- 0.0 | -40.5% | <0.001 | <0.001 | -92.46 | 29.9 | 423 | 61 | better |
| day04_p2 | cycle160 | 5.2 +- 0.1 | -18.3% | <0.001 | <0.001 | -32.61 | 41.4 | 424 | 43 | small |
