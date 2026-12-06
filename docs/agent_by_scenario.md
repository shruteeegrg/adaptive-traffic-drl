# Which trained agent for which scenario

Mean vehicles waiting over 30 simulated runs (30 minutes each); lower is better. Mixed fleet (62% motorcycles, 22% cars,
8% buses, 8% light goods), 10% left and 10% right turns, one lane per road, pairs layout (North+South, then East+West).
Raw numbers: `docs/evidence/agent_by_scenario_matrix.json` (all 10 agents, seeds from 30000) and
`docs/evidence/agent_by_scenario_confirm.json` (the leaders again, fresh seeds from 90000).

## All ten agents on all five scenarios (first set of runs)

| Agent | Morning rush | Tidal swing | Near capacity | Balanced | Quiet period |
|---|---|---|---|---|---|
| Fixed timer | 158.0 | 185.3 | 363.8 | 41.7 | 1.8 |
| Density rule | 74.9 | 106.1 | 339.4 | 20.1 | 0.5 |
| All-round (`gen_v2`) | 71.5 | **98.5** | 341.2 | **10.0** | **0.5** |
| Uneven roads 8:1 (`dqh_r8`) | **67.9** | 99.8 | **310.4** | 24.6 | 51.8 |
| Kathmandu tidal (`dqk_tidal`) | 74.5 | 103.1 | 348.8 | 23.5 | 1.0 |
| Kathmandu rush (`dqk_rush`) | 89.7 | 127.2 | 335.0 | 22.1 | 1.4 |
| Kathmandu peak (`dqk_peak`) | 81.1 | 111.8 | 351.0 | 36.4 | 1.1 |
| Tidal-flow (`dqfd_tidal`) | 131.7 | 153.6 | 406.6 | 27.8 | 1.2 |
| Rush-hour (`dqfd_rush`) | 114.6 | 145.8 | 357.8 | 41.0 | 3.5 |
| Early all-round (`gen`) | 111.0 | 147.2 | 389.0 | 26.9 | 1.0 |
| Uneven roads 4:1 (`dqh_r4`) | 129.8 | 140.8 | 436.7 | 154.4 | 0.8 |
| Uneven roads 2:1 (`dqh_r2`) | 203.0 | 209.0 | 434.1 | 131.3 | 51.7 |

## The leaders again on fresh runs (different random seeds)

| Scenario | Fixed | Density rule | Agent (waiting) |
|---|---|---|---|
| Morning rush | 155.6 | 74.9 | Uneven 8:1 **71.2**, Kathmandu tidal 75.6, All-round 78.8 |
| Tidal swing | 183.7 | 106.4 | Uneven 8:1 **101.7**, All-round 102.4, Kathmandu tidal 107.3 |
| Near capacity | 362.9 | 337.5 | Uneven 8:1 **313.1**, Kathmandu rush 333.5, All-round 346.2 |
| Balanced | 41.3 | 22.2 | All-round **10.4**, Kathmandu rush 22.0 |
| Quiet period | 1.8 | 0.5 | All-round 0.5, Kathmandu tidal 1.0 |

## Pairing used in the demo

| Scenario | Agent | Result against the density rule |
|---|---|---|
| Balanced | All-round | clear win (10.0 and 10.4 against 20.1 and 22.2) |
| Morning rush | Uneven roads 8:1 | small win (67.9 and 71.2 against 74.9) |
| Tidal swing | All-round | small win, a tie with Uneven 8:1 (98.5 and 102.4 against 106.1 and 106.4) |
| Near capacity | Uneven roads 8:1 | clear win (310.4 and 313.1 against 339.4 and 337.5) |
| Quiet period | All-round | tie (0.5 against 0.5): so few vehicles wait that nothing can do better |

Caveats: the pairing was picked from the first set of runs and confirmed on the second, but both sets share the same
simulator and traffic model. Differences of a few vehicles (Morning rush, Tidal swing) are small; the 30-run test in the
app says whether a given gap is more than luck. Uneven roads 8:1 is a poor choice for quiet traffic (51.8 waiting), so it
is paired only with the two heavy scenarios.
