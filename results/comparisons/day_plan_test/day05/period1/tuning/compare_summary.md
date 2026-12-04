Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day05_p1 | current | 4.9 +- 0.1 |  |  |  |  | 52.9 | 321 | 41 | reference |
| day05_p1 | cycle60 | 1.8 +- 0.0 | -64.4% | <0.001 | <0.001 | -111.72 | 18.3 | 325 | 116 | better |
| day05_p1 | cycle90 | 2.3 +- 0.0 | -53.8% | <0.001 | <0.001 | -96.59 | 24.0 | 328 | 82 | better |
| day05_p1 | cycle120 | 2.8 +- 0.0 | -42.9% | <0.001 | <0.001 | -63.30 | 29.9 | 324 | 64 | better |
| day05_p1 | cycle160 | 4.0 +- 0.0 | -18.2% | <0.001 | <0.001 | -26.49 | 43.0 | 328 | 44 | small |
