Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day04_p4 | current | 9.5 +- 0.1 |  |  |  |  | 49.7 | 648 | 41 | reference |
| day04_p4 | cycle60 | 3.7 +- 0.1 | -60.7% | <0.001 | <0.001 | -90.52 | 19.1 | 660 | 116 | better |
| day04_p4 | cycle90 | 4.7 +- 0.0 | -49.9% | <0.001 | <0.001 | -85.67 | 24.5 | 654 | 82 | better |
| day04_p4 | cycle120 | 6.2 +- 0.1 | -34.4% | <0.001 | <0.001 | -53.15 | 32.3 | 647 | 59 | better |
| day04_p4 | cycle160 | 7.9 +- 0.1 | -16.4% | <0.001 | <0.001 | -25.21 | 41.4 | 649 | 45 | small |
