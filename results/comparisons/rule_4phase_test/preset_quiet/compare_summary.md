Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_quiet | plan | 3.3 +- 0.0 |  |  |  |  | 48.4 | 236 | 41 | reference |
| preset_quiet | best | 1.4 +- 0.0 | -56.9% | <0.001 | <0.001 | -88.96 | 20.5 | 240 | 99 | small |
| preset_quiet | old | 1.0 +- 0.0 | -68.6% | <0.001 | <0.001 | -107.52 | 14.6 | 243 | 83 | better |
| preset_quiet | rule | 0.7 +- 0.0 | -78.3% | <0.001 | <0.001 | -105.74 | 9.9 | 244 | 99 | better |
