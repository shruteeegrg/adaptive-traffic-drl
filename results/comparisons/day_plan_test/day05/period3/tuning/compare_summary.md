Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p3 | current | 52.4 +- 7.3 |  |  |  |  | 72.5 | 1514 | 41 | reference |
| day05_p3 | cycle60 | 86.5 +- 12.9 | +65.0% | <0.001 | <0.001 | +5.17 | 96.0 | 1321 | 116 | worse |
| day05_p3 | cycle90 | 60.5 +- 11.0 | +15.5% | 0.105 | 0.027 | +1.39 | 79.3 | 1443 | 83 | tie |
| day05_p3 | cycle120 | 41.6 +- 5.4 | -20.6% | 0.010 | <0.001 | -2.68 | 67.5 | 1542 | 59 | better |
| day05_p3 | cycle160 | 36.6 +- 10.3 | -30.3% | 0.009 | <0.001 | -2.84 | 67.4 | 1581 | 44 | better |
