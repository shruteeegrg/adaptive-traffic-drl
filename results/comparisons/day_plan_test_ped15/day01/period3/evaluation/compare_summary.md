Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day01_p3 | current | 13.0 +- 0.0 |  |  |  |  | 50.3 | 882 | 41 | reference |
| day01_p3 | retimed | 6.4 +- 0.0 | -51.3% | <0.001 | <0.001 | -131.59 | 24.0 | 889 | 82 | better |
| day01_p3 | rule | 5.5 +- 0.0 | -57.5% | <0.001 | <0.001 | -115.32 | 20.8 | 894 | 96 | better |
