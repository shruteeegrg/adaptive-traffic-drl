Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_02 | fixed | 210.8 +- 2.6 | +47.6% | <0.001 | <0.001 | +15.67 | 51.1 | 1335 | 41 | worse |
| test_02 | rule | 142.8 +- 1.2 |  |  |  |  | 33.4 | 1518 | 55 | reference |
| test_02 | old | 147.7 +- 3.2 | +3.4% | 0.006 | 0.010 | +0.95 | 36.0 | 1502 | 49 | small |
| test_02 | new | 130.9 +- 2.4 | -8.3% | <0.001 | <0.001 | -2.96 | 33.1 | 1538 | 73 | better |
| test_02 | rule2 | 141.8 +- 2.2 | -0.7% | 0.440 | 0.390 | -0.25 | 34.8 | 1506 | 67 | tie |
