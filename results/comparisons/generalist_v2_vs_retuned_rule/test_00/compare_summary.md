Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_00 | fixed | 1.6 +- 0.0 | +796.8% | <0.001 | <0.001 | +72.45 | 12.4 | 449 | 41 | small |
| test_00 | rule | 0.2 +- 0.0 |  |  |  |  | 1.2 | 456 | 78 | reference |
| test_00 | old | 1.0 +- 0.0 | +456.9% | <0.001 | <0.001 | +16.63 | 7.6 | 452 | 45 | small |
| test_00 | new | 0.2 +- 0.0 | +0.9% | 0.605 | 0.424 | +0.17 | 1.2 | 456 | 80 | tie |
| test_00 | rule2 | 0.1 +- 0.0 | -29.6% | <0.001 | <0.001 | -6.16 | 0.8 | 456 | 88 | small |
