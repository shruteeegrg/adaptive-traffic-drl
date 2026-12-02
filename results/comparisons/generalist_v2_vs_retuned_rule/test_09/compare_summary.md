Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_09 | fixed | 5.0 +- 0.0 | +89.5% | <0.001 | <0.001 | +13.82 | 13.6 | 1225 | 41 | worse |
| test_09 | rule | 2.6 +- 0.1 |  |  |  |  | 6.9 | 1232 | 66 | reference |
| test_09 | old | 2.8 +- 0.1 | +6.8% | 0.004 | 0.002 | +0.97 | 7.4 | 1230 | 66 | small |
| test_09 | new | 2.2 +- 0.1 | -15.3% | <0.001 | <0.001 | -2.26 | 5.8 | 1232 | 85 | small |
| test_09 | rule2 | 1.8 +- 0.0 | -32.5% | <0.001 | <0.001 | -5.20 | 4.5 | 1237 | 148 | small |
