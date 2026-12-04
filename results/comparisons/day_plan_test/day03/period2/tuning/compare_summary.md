Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p2 | current | 12.6 +- 0.1 |  |  |  |  | 49.0 | 877 | 41 | reference |
| day03_p2 | cycle60 | 5.3 +- 0.7 | -57.9% | <0.001 | <0.001 | -24.42 | 20.1 | 895 | 116 | better |
| day03_p2 | cycle90 | 6.8 +- 0.0 | -46.2% | <0.001 | <0.001 | -87.92 | 26.0 | 886 | 78 | better |
| day03_p2 | cycle120 | 9.1 +- 0.1 | -28.3% | <0.001 | <0.001 | -51.77 | 34.8 | 881 | 59 | better |
| day03_p2 | cycle160 | 12.4 +- 0.1 | -2.2% | 0.004 | 0.046 | -3.20 | 47.9 | 875 | 44 | small |
