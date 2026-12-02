Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_10 | fixed | 1.1 +- 0.0 | +812.3% | <0.001 | <0.001 | +84.53 | 11.5 | 315 | 41 | small |
| test_10 | rule | 0.1 +- 0.0 |  |  |  |  | 1.1 | 320 | 30 | reference |
| test_10 | old | 0.2 +- 0.0 | +113.6% | <0.001 | <0.001 | +12.54 | 2.5 | 320 | 27 | small |
| test_10 | new | 0.1 +- 0.0 | -16.0% | <0.001 | <0.001 | -1.86 | 0.9 | 320 | 30 | small |
| test_10 | rule2 | 0.1 +- 0.0 | -22.0% | <0.001 | <0.001 | -4.30 | 0.8 | 320 | 32 | small |
