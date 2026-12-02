Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_09 | plan | 8.5 +- 0.0 |  |  |  |  | 49.2 | 599 | 41 | reference |
| test_09 | best | 3.5 +- 0.0 | -58.9% | <0.001 | <0.001 | -100.97 | 20.0 | 608 | 100 | better |
| test_09 | old | 2.4 +- 0.0 | -71.7% | <0.001 | <0.001 | -108.85 | 13.6 | 611 | 115 | better |
| test_09 | rule | 1.2 +- 0.0 | -85.9% | <0.001 | <0.001 | -113.12 | 6.6 | 613 | 217 | better |
