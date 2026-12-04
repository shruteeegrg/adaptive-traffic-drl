Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_morning_rush | plan | 17.9 +- 0.3 |  |  |  |  | 53.1 | 1120 | 41 | reference |
| preset_morning_rush | best | 27.7 +- 1.8 | +55.0% | <0.001 | <0.001 | +3.58 | 64.3 | 1047 | 100 | worse |
| preset_morning_rush | old | 7.2 +- 0.1 | -59.5% | <0.001 | <0.001 | -20.88 | 21.4 | 1140 | 91 | better |
| preset_morning_rush | rule | 5.8 +- 0.1 | -67.7% | <0.001 | <0.001 | -24.13 | 16.9 | 1144 | 132 | better |
