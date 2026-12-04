Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p2 | current | 12.6 +- 0.0 |  |  |  |  | 48.8 | 877 | 41 | reference |
| day03_p2 | retimed | 6.8 +- 0.0 | -46.2% | <0.001 | <0.001 | -108.99 | 25.9 | 886 | 78 | better |
| day03_p2 | rule | 5.4 +- 0.0 | -57.4% | <0.001 | <0.001 | -86.68 | 20.3 | 892 | 97 | better |
