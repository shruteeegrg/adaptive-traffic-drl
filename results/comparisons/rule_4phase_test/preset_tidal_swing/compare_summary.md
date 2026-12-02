Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_tidal_swing | plan | 26.0 +- 0.8 |  |  |  |  | 67.6 | 1138 | 41 | reference |
| preset_tidal_swing | best | 33.5 +- 1.1 | +29.1% | <0.001 | <0.001 | +3.66 | 73.5 | 1098 | 100 | worse |
| preset_tidal_swing | old | 7.5 +- 0.1 | -71.1% | <0.001 | <0.001 | -15.23 | 21.1 | 1189 | 90 | better |
| preset_tidal_swing | rule | 6.3 +- 0.1 | -75.6% | <0.001 | <0.001 | -16.26 | 17.7 | 1192 | 118 | better |
