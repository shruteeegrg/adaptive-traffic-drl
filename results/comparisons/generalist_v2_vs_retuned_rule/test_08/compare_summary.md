Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_08 | fixed | 1.1 +- 0.0 | +1660.4% | <0.001 | <0.001 | +66.89 | 11.5 | 347 | 41 | small |
| test_08 | rule | 0.1 +- 0.0 |  |  |  |  | 0.6 | 354 | 32 | reference |
| test_08 | old | 0.5 +- 0.0 | +670.4% | <0.001 | <0.001 | +49.96 | 5.0 | 354 | 36 | small |
| test_08 | new | 0.0 +- 0.0 | -45.8% | <0.001 | <0.001 | -5.82 | 0.3 | 354 | 32 | small |
| test_08 | rule2 | 0.0 +- 0.0 | -52.4% | <0.001 | <0.001 | -7.27 | 0.3 | 354 | 32 | small |
