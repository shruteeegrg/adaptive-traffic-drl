Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: rule. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_tidal_swing | fixed | 184.9 +- 5.0 | +57.5% | <0.001 | <0.001 | +6.69 | 52.8 | 1725 | 41 | worse |
| preset_tidal_swing | rule | 117.4 +- 4.5 |  |  |  |  | 43.7 | 1895 | 50 | reference |
| preset_tidal_swing | old | 146.9 +- 7.0 | +25.1% | <0.001 | <0.001 | +2.35 | 50.6 | 1820 | 40 | worse |
| preset_tidal_swing | new | 96.6 +- 7.1 | -17.7% | <0.001 | <0.001 | -1.65 | 39.4 | 1973 | 54 | better |
| preset_tidal_swing | rule2 | 106.6 +- 4.8 | -9.2% | 0.001 | <0.001 | -1.09 | 45.1 | 1940 | 64 | better |
