Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_04 | plan | 47.2 +- 1.0 |  |  |  |  | 65.0 | 921 | 41 | reference |
| test_04 | best | 72.0 +- 1.9 | +52.5% | <0.001 | <0.001 | +7.70 | 74.1 | 796 | 100 | worse |
| test_04 | old | 6.7 +- 0.1 | -85.7% | <0.001 | <0.001 | -26.66 | 21.6 | 1069 | 85 | better |
| test_04 | rule | 5.2 +- 0.1 | -89.0% | <0.001 | <0.001 | -27.65 | 16.6 | 1073 | 115 | better |
