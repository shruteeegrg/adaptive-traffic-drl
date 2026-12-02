Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_11 | fixed | 3.2 +- 0.0 | +505.6% | <0.001 | <0.001 | +92.90 | 12.5 | 867 | 41 | worse |
| test_11 | rule | 0.5 +- 0.0 |  |  |  |  | 1.7 | 868 | 57 | reference |
| test_11 | old | 0.5 +- 0.0 | -12.1% | <0.001 | <0.001 | -3.19 | 1.4 | 868 | 56 | small |
| test_11 | new | 0.3 +- 0.0 | -39.2% | <0.001 | <0.001 | -8.36 | 0.8 | 868 | 59 | small |
| test_11 | rule2 | 0.3 +- 0.0 | -34.5% | <0.001 | <0.001 | -11.03 | 0.9 | 867 | 64 | small |
