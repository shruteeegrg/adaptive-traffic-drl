Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_05 | fixed | 1.2 +- 0.0 | +1000.1% | <0.001 | <0.001 | +67.05 | 10.7 | 385 | 41 | small |
| test_05 | rule | 0.1 +- 0.0 |  |  |  |  | 0.9 | 385 | 33 | reference |
| test_05 | old | 0.6 +- 0.0 | +443.7% | <0.001 | <0.001 | +25.15 | 5.3 | 380 | 38 | small |
| test_05 | new | 0.1 +- 0.0 | -21.3% | <0.001 | <0.001 | -5.77 | 0.7 | 385 | 31 | small |
| test_05 | rule2 | 0.0 +- 0.0 | -55.5% | <0.001 | <0.001 | -10.02 | 0.4 | 385 | 34 | small |
