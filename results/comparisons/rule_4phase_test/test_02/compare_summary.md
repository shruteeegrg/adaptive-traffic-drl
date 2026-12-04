Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| test_02 | plan | 27.7 +- 0.3 |  |  |  |  | 62.3 | 973 | 41 | reference |
| test_02 | best | 31.9 +- 0.4 | +15.1% | <0.001 | <0.001 | +6.17 | 63.9 | 943 | 100 | worse |
| test_02 | old | 6.0 +- 0.1 | -78.2% | <0.001 | <0.001 | -51.88 | 19.9 | 1035 | 93 | better |
| test_02 | rule | 4.3 +- 0.1 | -84.6% | <0.001 | <0.001 | -56.10 | 13.9 | 1040 | 127 | better |
