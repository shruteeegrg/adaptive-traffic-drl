Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_05 | plan | 2.5 +- 0.0 |  |  |  |  | 44.3 | 196 | 41 | reference |
| test_05 | best | 1.1 +- 0.0 | -55.8% | <0.001 | <0.001 | -48.91 | 19.6 | 197 | 100 | small |
| test_05 | old | 0.2 +- 0.0 | -91.0% | <0.001 | <0.001 | -91.09 | 4.0 | 202 | 95 | better |
| test_05 | rule | 0.1 +- 0.0 | -95.0% | <0.001 | <0.001 | -100.88 | 2.2 | 204 | 98 | better |
