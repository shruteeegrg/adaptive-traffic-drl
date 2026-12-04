Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_00 | plan | 3.1 +- 0.0 |  |  |  |  | 48.0 | 224 | 41 | reference |
| test_00 | best | 1.3 +- 0.0 | -58.8% | <0.001 | <0.001 | -77.96 | 19.7 | 227 | 100 | small |
| test_00 | old | 0.6 +- 0.0 | -82.0% | <0.001 | <0.001 | -114.51 | 8.5 | 229 | 92 | better |
| test_00 | rule | 0.3 +- 0.0 | -90.7% | <0.001 | <0.001 | -137.19 | 4.3 | 232 | 110 | better |
