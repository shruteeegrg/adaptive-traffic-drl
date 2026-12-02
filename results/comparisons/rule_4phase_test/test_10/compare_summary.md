Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_10 | plan | 2.4 +- 0.0 |  |  |  |  | 49.3 | 172 | 41 | reference |
| test_10 | best | 1.1 +- 0.0 | -55.4% | <0.001 | <0.001 | -68.60 | 21.9 | 174 | 100 | small |
| test_10 | old | 0.3 +- 0.0 | -85.9% | <0.001 | <0.001 | -128.23 | 6.7 | 174 | 67 | better |
| test_10 | rule | 0.2 +- 0.0 | -90.3% | <0.001 | <0.001 | -135.33 | 4.5 | 178 | 71 | better |
