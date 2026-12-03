Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day07_p2 | current | 9.1 +- 0.1 |  |  |  |  | 48.7 | 631 | 41 | reference |
| day07_p2 | cycle60 | 3.1 +- 0.1 | -65.6% | <0.001 | <0.001 | -73.86 | 16.2 | 649 | 116 | better |
| day07_p2 | cycle90 | 4.5 +- 0.1 | -51.2% | <0.001 | <0.001 | -74.46 | 23.4 | 645 | 78 | better |
| day07_p2 | cycle120 | 5.8 +- 0.1 | -36.9% | <0.001 | <0.001 | -51.88 | 30.5 | 640 | 58 | better |
| day07_p2 | cycle160 | 7.7 +- 0.1 | -16.1% | <0.001 | <0.001 | -19.43 | 40.7 | 638 | 44 | small |
