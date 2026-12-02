Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_08 | plan | 2.5 +- 0.0 |  |  |  |  | 50.8 | 178 | 41 | reference |
| test_08 | best | 1.1 +- 0.0 | -58.4% | <0.001 | <0.001 | -92.49 | 21.1 | 178 | 100 | small |
| test_08 | old | 0.4 +- 0.0 | -85.8% | <0.001 | <0.001 | -144.94 | 7.1 | 183 | 81 | better |
| test_08 | rule | 0.2 +- 0.0 | -92.1% | <0.001 | <0.001 | -153.91 | 3.9 | 183 | 81 | better |
