Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day00_p3 | current | 2.5 +- 0.0 |  |  |  |  | 48.8 | 174 | 41 | reference |
| day00_p3 | retimed | 1.3 +- 0.0 | -46.7% | <0.001 | <0.001 | -46.31 | 25.7 | 176 | 78 | small |
| day00_p3 | rule | 0.3 +- 0.0 | -89.2% | <0.001 | <0.001 | -90.20 | 4.6 | 184 | 66 | better |
