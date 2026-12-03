# Day plan: do the recommendations hold up on traffic the advisor has not seen?

`traffic-drl advise-day` recommends, for each period of a day, a timing without detectors (keep the current plan or use a
re-timed fixed plan) and with detectors (the density rule, only if it clearly beats the best fixed option). This is the
check of those recommendations. Script: `scripts/eval_day.py`; data: `results/comparisons/day_plan_test/`.

## Method

- 8 random days of 4 periods (night, morning, midday, evening) = 32 periods, drawn from a fixed seed. Junction: one road at
  a time, current plan 40 s of green per road, mixed vehicles, 10% left and 10% right turns. Loads from 0.04 to 0.94.
- The advisor works as shipped: re-timed plan chosen on selection seeds (20000+, 4 runs per candidate), options judged on
  test seeds (30000+, 20 runs each).
- **The check:** the options it recommended are run again against the current plan on fresh seeds (50000+, 20 runs each),
  which played no part in any choice. A recommendation counts as holding up if it is better than the current plan there
  (p < 0.05 and a 5% / 2-vehicle change, the same rule as everywhere else).

## Results

| | Without detectors | With detectors |
|---|---|---|
| Recommendation | re-time 28 periods, keep current in 4 | rule in 12, re-timed in 19, keep current in 1 |
| Better than current on fresh seeds | 28 of 28 changed periods | 31 of 31 changed periods |
| Worse than current on fresh seeds | 0 | 0 |
| Change in waiting, advisor's claim (mean over periods) | -53.3% | -67.1% |
| Change in waiting, fresh seeds (mean over periods) | -53.3% | -67.1% |
| Geometric-mean change, fresh seeds | -50.4% | -60.7% |

- The advisor's claims were not inflated: claimed and fresh-seed changes agree to within 0.1 percentage point.
- It kept the current plan in the 4 periods with the lightest traffic (load 0.04 to 0.12), where a 40 s plan has nothing
  to gain. With detectors the rule was chosen in the 12 periods where it clearly beat the best fixed option.

## With a pedestrian-safe minimum green (15 s, now the default)

The same 8 days, same seeds, but no road may get less than 15 s of green (`--min-green 15`; the density rule's minimum
is raised to match). Data: `results/comparisons/day_plan_test_ped15/`.

| | Without detectors | With detectors |
|---|---|---|
| Recommendation | re-time 25 periods, keep current in 7 | rule in 10, re-timed in 21, keep current in 1 |
| Better than current on fresh seeds | 25 of 25 changed periods | 31 of 31 changed periods |
| Worse than current on fresh seeds | 0 | 0 |
| Change in waiting, claim vs fresh seeds (mean) | -39.4% vs -39.5% | -56.3% vs -56.2% |
| Geometric-mean change, fresh seeds | -38.8% | -50.3% |

Requiring pedestrian-safe greens costs about 14 points of the gain (-53% to -39% without detectors, -67% to -56% with),
and the advisor keeps the current plan in 3 more periods. The recommendations still hold up on fresh seeds, and the
shortest green in any re-timed plan is 15 s. This is the version to quote.

## Caveats (read these before quoting the numbers)

1. **The baseline is a weak plan.** A 40 s green per road gives a 172 s cycle, which is far too long for light and moderate
   traffic, so nearly any shorter cycle wins. The result says the advisor finds those gains reliably; it does not say Kathmandu
   junctions will see -50%. The figure depends on how close the real current plan is to a good one.
2. **Short greens (first run only).** In the first run (floor 10 s), 25 of the 28 re-timed periods had a green under 15 s, which
   a zebra crossing cannot use (about 13 s needed). That is why the default floor is now 15 s (table above). Pedestrians are
   still not modelled: the floor guarantees crossing time, not that people actually cross safely or how they delay vehicles.
3. Simulated traffic only: one junction, one lane per road, vehicle mix assumed, no real counts.
4. 20 runs per option is a "preliminary" confidence by the advisor's own scale (firm needs 100).
5. The learned agents are not part of the day plan (they exist for the opposite-roads layout only).

## Reproduce

```bash
python scripts/eval_day.py --days 8 --episodes 20 --tune 4 --min-green 10 --out-dir results/comparisons/day_plan_test        # first run
python scripts/eval_day.py --days 8 --episodes 20 --tune 4 --min-green 15 --out-dir results/comparisons/day_plan_test_ped15  # pedestrian-safe
```

Takes a long time on a laptop (all 32 periods run in one process pool).
