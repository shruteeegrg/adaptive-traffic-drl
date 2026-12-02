Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_07 | fixed | 1.6 +- 0.0 | +572.5% | <0.001 | <0.001 | +71.60 | 11.8 | 477 | 41 | small |
| test_07 | rule | 0.2 +- 0.0 |  |  |  |  | 1.6 | 475 | 52 | reference |
| test_07 | old | 0.8 +- 0.0 | +221.4% | <0.001 | <0.001 | +26.02 | 5.5 | 475 | 48 | small |
| test_07 | new | 0.4 +- 0.0 | +58.5% | <0.001 | <0.001 | +9.07 | 2.6 | 476 | 45 | small |
| test_07 | rule2 | 0.2 +- 0.0 | -31.6% | <0.001 | <0.001 | -5.92 | 1.0 | 475 | 62 | small |
