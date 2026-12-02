Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_06 | fixed | 94.5 +- 1.6 | +6.2% | <0.001 | <0.001 | +1.38 | 39.7 | 1468 | 41 | worse |
| test_06 | rule | 89.0 +- 2.0 |  |  |  |  | 39.2 | 1483 | 42 | reference |
| test_06 | old | 51.5 +- 6.9 | -42.1% | <0.001 | <0.001 | -3.42 | 31.8 | 1617 | 71 | better |
| test_06 | new | 47.8 +- 3.6 | -46.2% | <0.001 | <0.001 | -6.57 | 26.9 | 1642 | 89 | better |
| test_06 | rule2 | 69.7 +- 5.8 | -21.7% | <0.001 | <0.001 | -2.07 | 31.1 | 1557 | 75 | better |
