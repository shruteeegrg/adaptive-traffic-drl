# Impact report: does it recognise whether the applied timing worked?

`traffic-drl impact` (and the "After you have applied it" box on the Plan a day screen) compares the change in stopped vehicles
that the client counted before and after applying a recommended timing with the change the day plan predicted. Only the relative
change is compared. Script: `scripts/eval_impact.py`; data: `results/comparisons/impact_report_test/`.

## Method

There is no real junction data, so the fresh-seed runs of the day-plan exam (`results/comparisons/day_plan_test_ped15`, 32 periods) stand
in for counts at the junction. For each period where a change was recommended (35 period-and-option cases), the current plan's runs are
the "before" counts and the recommended option's runs on *different* seeds are the "after" counts. Three situations:

- **applied:** the recommended change was made. Should be judged "worked as predicted".
- **nothing:** nothing was changed (after = more runs of the current plan). Should *not* be judged an improvement.
- **bad:** the change made things worse (before and after swapped). Should be judged "got worse".

Counts are optionally made noisier by multiplying each by exp(N(0, noise)), to mimic miscounting and day-to-day variation
(noise 0.4 is about a 40% spread, 0.8 is very noisy).

## Results (cases judged correctly, out of 35 each)

| Counts before and after | Noise | Change made: "worked" | Nothing changed: no false improvement | Made worse: "got worse" |
|---|---|---|---|---|
| 5 | none | 35 | 33 (2 false improvements) | 35 |
| 10 | none | 35 | 35 | 35 |
| 5 | 0.4 | 21 (2 more as "helped less than predicted") | 31 (4 false alarms of 35) | 25 |
| 10 | 0.4 | 33 | 33 (2 false alarms) | 31 |
| 5 | 0.8 | 3 | 33 | 9 |
| 10 | 0.8 | 14 | 33 | 16 |

"Worked" counts both "worked as predicted" and "helped, but less than predicted". When nothing changed, about 5% of cases (2 of 35)
were wrongly called an improvement or a worsening, which is what the 5% significance threshold allows.

## What this means

- With clean counts it classifies correctly, including telling "made it worse" from "no change".
- It rarely raises a false alarm, but with few or noisy counts it often answers "no clear change" when the change really did help. Treat
  "no clear change" as "not proven", not "did not work". With ordinary human counting noise (about 0.4) 10 counts are enough to
  catch most real improvements; 5 miss about 40%. With very noisy counts even 10 miss more than half, so the app and the report ask for
  10 or more counts and warn about this.
- It checks that the traffic after the change was like the traffic in the plan: more than 25% different and it refuses to judge.

## Caveats

1. The "counts" are simulated averages with artificial noise, not real counts. Real noise has structure (rush-hour drift, rain,
   different days) that this does not capture. The real check is a pilot at a junction.
2. The "before" and "after" runs come from the same simulator, so the prediction is not independent of the world being counted.
3. The 25% traffic-difference limit and the 15-point tolerance for "as predicted" are judgement calls, not tuned values.
4. With-detector cases where the re-timed plan was recommended too were skipped (they duplicate the without-detector case).

## Reproduce

```bash
python scripts/eval_impact.py --exam results/comparisons/day_plan_test_ped15 --out-dir results/comparisons/impact_report_test/noise_0.4 --counts 5 10 --noise 0.4
```
