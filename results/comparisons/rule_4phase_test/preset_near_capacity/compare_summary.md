Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_near_capacity | plan | 31.1 +- 0.7 |  |  |  |  | 60.7 | 1595 | 41 | reference |
| preset_near_capacity | best | 69.6 +- 2.8 | +123.7% | <0.001 | <0.001 | +8.75 | 90.7 | 1385 | 100 | worse |
| preset_near_capacity | old | 26.5 +- 1.0 | -14.9% | <0.001 | <0.001 | -2.61 | 52.9 | 1599 | 52 | better |
| preset_near_capacity | rule | 26.7 +- 0.9 | -14.3% | <0.001 | <0.001 | -2.64 | 53.1 | 1599 | 52 | better |
