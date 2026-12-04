Metric: mean_total_waiting (lower is better). 4 episodes per cell, fresh seeds from 20000, the same traffic for every controller. Reference: current. Verdict needs p < 0.05 (Welch) and a change of at least 5% and 2 (units of the metric).

| Scenario | Controller | Waiting (mean +- 95% CI) | Change vs ref | p (Welch) | p (paired) | Cohen d | Wait/vehicle (s) | Veh/hour | Switches | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| day03_p3 | current | 3.4 +- 0.0 |  |  |  |  | 52.4 | 224 | 41 | reference |
| day03_p3 | cycle60 | 1.0 +- 0.0 | -69.6% | <0.001 | <0.001 | -130.77 | 15.5 | 228 | 126 | better |
| day03_p3 | cycle90 | 1.7 +- 0.0 | -50.4% | <0.001 | <0.001 | -128.32 | 25.7 | 229 | 78 | small |
| day03_p3 | cycle120 | 2.1 +- 0.1 | -36.8% | <0.001 | <0.001 | -55.10 | 32.8 | 228 | 61 | small |
| day03_p3 | cycle160 | 2.8 +- 0.0 | -18.1% | <0.001 | <0.001 | -100.54 | 42.7 | 226 | 44 | small |
