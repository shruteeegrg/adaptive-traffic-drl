Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p2 | current | 12.6 +- 0.0 |  |  |  |  | 48.8 | 877 | 41 | reference |
| day03_p2 | retimed | 5.3 +- 0.1 | -57.9% | <0.001 | <0.001 | -51.23 | 20.1 | 894 | 116 | better |
| day03_p2 | rule | 3.6 +- 0.0 | -71.3% | <0.001 | <0.001 | -112.58 | 13.4 | 897 | 185 | better |
