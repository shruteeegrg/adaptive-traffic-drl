Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_03 | plan | 227.0 +- 0.8 |  |  |  |  | 72.8 | 1564 | 41 | reference |
| test_03 | best | 265.9 +- 1.0 | +17.1% | <0.001 | <0.001 | +19.91 | 78.0 | 1377 | 100 | worse |
| test_03 | old | 217.9 +- 0.9 | -4.0% | <0.001 | <0.001 | -5.29 | 71.5 | 1584 | 43 | small |
| test_03 | rule | 202.9 +- 0.9 | -10.6% | <0.001 | <0.001 | -13.57 | 69.1 | 1656 | 23 | better |
