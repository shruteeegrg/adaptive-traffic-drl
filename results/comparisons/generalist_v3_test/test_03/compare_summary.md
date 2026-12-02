Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_03 | fixed | 716.8 +- 0.1 | +0.2% | 0.037 | 0.041 | +0.71 | 41.4 | 2041 | 41 | small |
| test_03 | rule | 715.3 +- 1.5 |  |  |  |  | 41.3 | 2046 | 41 | reference |
| test_03 | old | 724.6 +- 4.0 | +1.3% | <0.001 | <0.001 | +1.44 | 43.9 | 1991 | 45 | small |
| test_03 | new | 766.7 +- 2.5 | +7.2% | <0.001 | <0.001 | +11.91 | 50.9 | 1817 | 48 | worse |
| test_03 | rule2 | 674.2 +- 8.0 | -5.7% | <0.001 | <0.001 | -3.33 | 32.9 | 2195 | 85 | better |
