Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_11 | plan | 6.0 +- 0.0 |  |  |  |  | 48.5 | 425 | 41 | reference |
| test_11 | best | 2.5 +- 0.0 | -58.1% | <0.001 | <0.001 | -88.71 | 20.1 | 433 | 100 | better |
| test_11 | old | 1.1 +- 0.0 | -81.3% | <0.001 | <0.001 | -140.15 | 8.7 | 439 | 105 | better |
| test_11 | rule | 0.6 +- 0.0 | -90.3% | <0.001 | <0.001 | -132.76 | 4.3 | 438 | 171 | better |
