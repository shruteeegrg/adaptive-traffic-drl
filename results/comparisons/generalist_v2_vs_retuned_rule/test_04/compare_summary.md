Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_04 | fixed | 96.6 +- 1.6 | +2320.6% | <0.001 | <0.001 | +38.72 | 21.8 | 1815 | 41 | worse |
| test_04 | rule | 4.0 +- 0.1 |  |  |  |  | 5.6 | 2174 | 63 | reference |
| test_04 | old | 3.9 +- 0.1 | -1.8% | 0.269 | 0.241 | -0.36 | 5.4 | 2172 | 67 | tie |
| test_04 | new | 5.1 +- 0.8 | +27.8% | 0.013 | 0.011 | +0.87 | 5.8 | 2168 | 67 | small |
| test_04 | rule2 | 4.6 +- 0.1 | +16.3% | <0.001 | <0.001 | +2.64 | 6.9 | 2170 | 88 | small |
