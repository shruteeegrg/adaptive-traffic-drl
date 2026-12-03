Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p4 | current | 6.8 +- 0.0 |  |  |  |  | 49.9 | 473 | 41 | reference |
| day03_p4 | cycle60 | 2.4 +- 0.0 | -64.2% | <0.001 | <0.001 | -175.60 | 17.4 | 475 | 116 | better |
| day03_p4 | cycle90 | 3.4 +- 0.1 | -50.4% | <0.001 | <0.001 | -82.90 | 24.3 | 474 | 83 | better |
| day03_p4 | cycle120 | 4.5 +- 0.0 | -34.4% | <0.001 | <0.001 | -83.55 | 32.4 | 475 | 61 | better |
| day03_p4 | cycle160 | 6.2 +- 0.1 | -8.7% | <0.001 | <0.001 | -17.53 | 45.5 | 471 | 43 | small |
