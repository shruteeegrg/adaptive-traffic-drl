Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_07 | plan | 3.4 +- 0.0 |  |  |  |  | 48.6 | 242 | 41 | reference |
| test_07 | best | 1.4 +- 0.0 | -59.0% | <0.001 | <0.001 | -117.24 | 19.8 | 245 | 100 | better |
| test_07 | old | 0.6 +- 0.0 | -82.7% | <0.001 | <0.001 | -254.97 | 8.3 | 246 | 69 | better |
| test_07 | rule | 0.4 +- 0.0 | -87.7% | <0.001 | <0.001 | -409.45 | 5.8 | 247 | 105 | better |
