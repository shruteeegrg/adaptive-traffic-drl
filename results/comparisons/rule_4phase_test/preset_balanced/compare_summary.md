Metric: mean_total_waiting (lower is better). 20 episodes per cell, fresh seeds from 30000, the same traffic for every controller. Reference: plan. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| preset_balanced | plan | 14.4 +- 0.0 |  |  |  |  | 50.6 | 971 | 41 | reference |
| preset_balanced | best | 5.8 +- 0.0 | -59.9% | <0.001 | <0.001 | -112.01 | 19.8 | 992 | 100 | better |
| preset_balanced | old | 5.5 +- 0.1 | -61.7% | <0.001 | <0.001 | -95.58 | 18.9 | 992 | 101 | better |
| preset_balanced | rule | 4.8 +- 0.1 | -66.6% | <0.001 | <0.001 | -79.82 | 16.2 | 993 | 168 | better |
