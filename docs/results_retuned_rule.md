# Re-tuning the density rule on mixed traffic

The density rule used as the benchmark was tuned on cars-only traffic (`results/tuning/actuated`), while clients build
mixed-fleet traffic with turns. This page re-tunes it on that kind of traffic and repeats the comparison with the
generalist agent v2 (`docs/results_generalist_v2.md`).

## Method

- **Tuning set:** the 8 `select` scenarios of the client-style pool (`configs/scenarios/client_pool/select`), 5 episodes each,
  selection seeds 20000+. The test pool and test seeds (30000+) were not used for tuning.
- **Grid:** min green 5/10/15 s, max green 30/40/60 s, switch ratio 1.5/2.5/4/6, gap 0/1 vehicles (72 rules), plus fixed timers
  of 20/30/40/50/60 s. Ranked by geometric-mean waiting across the pool (`scripts/tune_rule_pool.py`).
- **Result:** best rule `min=5, max=40, ratio=1.5, gap=1`, score 4.06 against 4.67 for the old settings (`min=10, max=40,
  ratio=4, gap=0`); best fixed timer 20 s (6.19) against 8.66 for 40 s. Full table: `results/tuning/rule_mixed/summary.md`.
- **Exam:** the 17 test scenarios, 20 episodes per controller, test seeds from 30000, original rule, re-tuned rule and the
  shipped generalist v2 on identical runs (`scripts/eval_generalist.py --rule2 ...`, output in
  `results/comparisons/generalist_v2_vs_retuned_rule`). The settings were fixed on the select pool before this was run.

## Results

Re-tuned rule (actuated:min=5,max=40,ratio=1.5,gap=1):
| Scenario | Rule | Re-tuned rule | New agent | Re-tuned vs rule | New vs re-tuned |
|---|---|---|---|---|---|
| preset_balanced | 34.7 | 18.6 | 9.8 | better | better |
| preset_morning_rush | 84.0 | 75.3 | 70.8 | better | tie |
| preset_near_capacity | 366.0 | 340.3 | 341.4 | better | tie |
| preset_quiet | 0.5 | 0.5 | 0.5 | tie | small |
| preset_tidal_swing | 117.4 | 106.6 | 96.6 | better | better |
| test_00 | 0.2 | 0.1 | 0.2 | small | small |
| test_01 | 0.8 | 0.3 | 0.7 | small | small |
| test_02 | 142.8 | 141.8 | 130.9 | tie | better |
| test_03 | 715.3 | 674.2 | 724.6 | better | worse |
| test_04 | 4.0 | 4.6 | 5.1 | small | tie |
| test_05 | 0.1 | 0.0 | 0.1 | small | small |
| test_06 | 89.0 | 69.7 | 51.5 | better | better |
| test_07 | 0.2 | 0.2 | 0.4 | small | small |
| test_08 | 0.1 | 0.0 | 0.0 | small | small |
| test_09 | 2.6 | 1.8 | 2.2 | small | small |
| test_10 | 0.1 | 0.1 | 0.1 | small | small |
| test_11 | 0.5 | 0.3 | 0.5 | small | small |

Re-tuned rule vs original rule: better in 6, tie or small in 11, worse in 0.
New agent vs re-tuned rule: better in 4, tie or small in 12, worse in 1.
Geometric mean waiting vs original rule: re-tuned rule -11.3%; new agent vs re-tuned rule -1.2%.

## How to read this

- **Most of the agent's earlier lead was a mis-tuned rule.** Re-tuned, the rule is better than the original in 6 of 17 scenarios
  and worse in none, 11.3% lower waiting overall. The agent's lead over the re-tuned rule is 1.2% overall: better in 4
  scenarios, tied or small in 12, significantly worse in 1 (`test_03`, the heaviest, where the rule keeps vehicles moving
  better at saturation).
- **Honest claim:** on mixed traffic the learned agent matches a well-tuned density rule and is not clearly better. The rule is
  now the default in the advisor, the live comparison and client training jobs (`traffic_drl/advisor.py`, `cli.py`,
  `training_job.py`).
- The tuning used 5 episodes per scenario, so the ranking among near-equal settings is noisy; the gain over the old settings
  is large and held on the untouched test pool.
- Single junction, one lane per road, two phases; simulation only.

## Retraining the agent against the re-tuned rule (generalist v3)

The recipe `configs/dqn_v_dqfd_r2.yaml` takes the demonstrations from the re-tuned rule. Eight runs (4 seeds x 2 network sizes,
300 episodes) were trained on the same client-style train pool and scored on the select pool (3 episodes per scenario, seeds
20000+) against the re-tuned rule (4.03) and the fixed timer (8.83).

| Run | Select waiting |
|---|---|
| h64_s1 | **4.11** |
| h128_s1 | 4.27 |
| h128_s2 | 4.28 |
| h64_s0 | 4.33 |
| h128_s3 | 4.49 |
| h64_s3 | 4.57 |
| h64_s2 | 5.63 |
| h128_s0 | 5.88 |

The best run, h64_s1 (4.11), is about 2% behind the re-tuned rule on the select pool; the spread between seeds is again large.
It was run once on the 17 test scenarios (20 episodes, seeds 30000+; `results/comparisons/generalist_v3_test`):

- v3 vs re-tuned rule: better in 2, tie or small in 13, worse in 2; geometric-mean waiting -5.4%.
- v3 vs the shipped generalist v2: better in 0, worse in 3 (`preset_tidal_swing` 114.4 vs 96.6, `test_02` 142.5 vs 130.9, `test_03`
  766.7 vs 724.6, all heavy traffic); geometric mean -4.2%, driven by light and medium scenarios where differences are small.

**Decision:** generalist v2 stays the shipped agent. v3 is not better where it matters (heavy traffic), and a 4% geometric-mean
gain from near-zero waits is not a practical gain. Across both training rounds the learned agent ties a well-tuned density rule
on mixed traffic; it is not reliably better.
