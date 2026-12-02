Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_01 | fixed | 2.8 +- 0.0 | +233.1% | <0.001 | <0.001 | +25.14 | 12.6 | 776 | 41 | small |
| test_01 | rule | 0.8 +- 0.0 |  |  |  |  | 3.7 | 785 | 73 | reference |
| test_01 | old | 0.7 +- 0.0 | -18.7% | <0.001 | <0.001 | -2.83 | 3.0 | 786 | 75 | small |
| test_01 | new | 0.3 +- 0.0 | -66.3% | <0.001 | <0.001 | -10.86 | 1.2 | 786 | 91 | small |
| test_01 | rule2 | 0.3 +- 0.0 | -65.0% | <0.001 | <0.001 | -10.67 | 1.2 | 786 | 90 | small |
