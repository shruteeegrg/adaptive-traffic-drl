Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day06_p2 | current | 2.5 +- 0.0 |  |  |  |  | 50.7 | 170 | 41 | reference |
| day06_p2 | cycle60 | 0.8 +- 0.0 | -65.8% | <0.001 | <0.001 | -163.51 | 16.8 | 175 | 115 | small |
| day06_p2 | cycle90 | 1.3 +- 0.0 | -48.9% | <0.001 | <0.001 | -251.13 | 25.6 | 172 | 78 | small |
| day06_p2 | cycle120 | 1.6 +- 0.0 | -36.7% | <0.001 | <0.001 | -161.30 | 31.7 | 175 | 58 | small |
| day06_p2 | cycle160 | 2.2 +- 0.0 | -11.0% | <0.001 | <0.001 | -58.66 | 45.1 | 172 | 44 | small |
