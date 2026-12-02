Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_01 | plan | 5.1 +- 0.0 |  |  |  |  | 45.9 | 381 | 41 | reference |
| test_01 | best | 2.2 +- 0.0 | -56.8% | <0.001 | <0.001 | -71.01 | 19.8 | 391 | 100 | better |
| test_01 | old | 1.1 +- 0.0 | -78.4% | <0.001 | <0.001 | -120.76 | 9.9 | 392 | 114 | better |
| test_01 | rule | 0.5 +- 0.0 | -90.6% | <0.001 | <0.001 | -138.59 | 4.2 | 394 | 173 | better |
