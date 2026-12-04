Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_06 | plan | 13.2 +- 0.0 |  |  |  |  | 49.6 | 904 | 41 | reference |
| test_06 | best | 5.6 +- 0.0 | -57.1% | <0.001 | <0.001 | -106.07 | 21.0 | 918 | 100 | better |
| test_06 | old | 5.1 +- 0.0 | -61.1% | <0.001 | <0.001 | -92.68 | 19.0 | 918 | 95 | better |
| test_06 | rule | 3.9 +- 0.0 | -70.2% | <0.001 | <0.001 | -111.55 | 14.4 | 921 | 180 | better |
