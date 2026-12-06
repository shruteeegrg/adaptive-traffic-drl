"""The impact report: after a recommended timing has been applied, did it do what the day plan predicted?

The client counts stopped vehicles (all four roads together, at the red) at several moments in each period, before the
change and after it, and says which option they applied. For each period this compares the observed change with the
change the simulation predicted, as Google's Green Light does with its impact report a few weeks after a change.

Only the RELATIVE change is compared. Absolute numbers differ between a simulation and real streets, so the prediction
is judged by "waiting fell by about X%", never by "the count should be Y". All decisions are pure functions (no SUMO).

  outcome            meaning
  matches            waiting fell, clearly, by at least about as much as predicted (within TOLERANCE points)
  less_than_predicted waiting fell clearly, but by clearly less than predicted
  no_change          no clear difference between before and after counts
  worse              waiting clearly rose
  different_traffic  the traffic after the change is more than DEMAND_TOLERANCE away from what the plan assumed, so
                     the prediction does not apply and the before/after comparison is not like for like
  need_more_counts   fewer than MIN_COUNTS counts before or after
  nothing_applied    the plan said to keep the current timing there
  not_measured       no counts were given for the period
"""

from traffic_drl import compare, stats

MIN_COUNTS = 5            # counts needed before and after, per period
TOLERANCE = 15.0          # percentage points a result may fall short of the prediction and still "match"
DEMAND_TOLERANCE = 0.25   # fraction by which the real hourly traffic may differ from the assumed one
MIN_ABS = 1.0             # practical size, in vehicles, below which a change in a count is not worth acting on
OPTIONS = ("without_detectors", "with_detectors")


class ImpactError(ValueError):
    """The observations cannot be used (bad shape or values)."""


def _counts(values, where: str) -> list:
    if not isinstance(values, (list, tuple)):
        raise ImpactError(f"{where}: give a list of counts")
    out = []
    for v in values:
        try:
            x = float(v)
        except (TypeError, ValueError):
            raise ImpactError(f"{where}: '{v}' is not a number") from None
        if not 0 <= x <= 1000:
            raise ImpactError(f"{where}: counts must be between 0 and 1000 (got {x:g})")
        out.append(x)
    return out


def parse_counts(text: str, where: str = "counts") -> list:
    """'12, 9; 15 11' -> [12, 9, 15, 11]. Commas, semicolons, spaces and new lines all separate numbers."""
    return _counts([t for t in text.replace(",", " ").replace(";", " ").split() if t], where)


def demand_shift(assumed: dict, observed: dict) -> float:
    """Fractional difference between the total hourly traffic observed and the one assumed (0.1 = 10% more)."""
    a, o = sum(float(v) for v in assumed.values()), sum(float(observed.get(k, 0)) for k in assumed)
    return (o - a) / a if a else 0.0


def assess_period(period: dict, obs: dict) -> dict:
    """One period of a day advice against its observation {"applied", "before", "after", optional "vehicles_per_hour_after" per road or "total_vehicles_per_hour_after"}."""
    applied = obs.get("applied", "without_detectors")
    if applied not in OPTIONS:
        raise ImpactError(f"{period['label']}: 'applied' must be one of {', '.join(OPTIONS)}")
    rec = period[applied]
    base = {"label": period["label"], "applied": applied, "choice": rec["choice"], "predicted_change_pct": rec["change_pct"]}
    if rec["choice"] == "current":
        return {**base, "outcome": "nothing_applied"}
    before = _counts(obs.get("before", []), f"{period['label']} before")
    after = _counts(obs.get("after", []), f"{period['label']} after")
    if len(before) < MIN_COUNTS or len(after) < MIN_COUNTS:
        return {**base, "outcome": "need_more_counts", "n_before": len(before), "n_after": len(after)}
    if not any(before):
        raise ImpactError(f"{period['label']}: every count before the change is 0, so there is nothing to compare with. Check the counts.")
    shift = None
    if obs.get("vehicles_per_hour_after"):
        shift = demand_shift(period["rates"], obs["vehicles_per_hour_after"])
    elif obs.get("total_vehicles_per_hour_after"):
        assumed = sum(float(v) for v in period["rates"].values())
        shift = (float(obs["total_vehicles_per_hour_after"]) - assumed) / assumed if assumed else None
    mb, ma = stats.mean(before), stats.mean(after)
    observed = 100.0 * (ma - mb) / mb if mb else 0.0
    p = stats.welch_t_test(after, before)["p"]
    verdict = compare.verdict(mb, ma, p, 0.05, MIN_ABS)
    res = {**base, "n_before": len(before), "n_after": len(after), "mean_before": mb, "mean_after": ma,
           "observed_change_pct": observed, "p": p, "verdict": verdict, "demand_shift": shift}
    if shift is not None and abs(shift) > DEMAND_TOLERANCE:
        res["outcome"] = "different_traffic"
    elif verdict == "worse":
        res["outcome"] = "worse"
    elif verdict != "better":
        res["outcome"] = "no_change"
    else:
        res["outcome"] = "matches" if observed <= rec["change_pct"] + TOLERANCE else "less_than_predicted"
    return res


def assess(advice: dict, observations: dict) -> dict:
    """Assess every period of a day advice. `observations` = {"periods": [{"label", "applied", "before", "after", ...}]}."""
    entries = observations.get("periods") if isinstance(observations, dict) else None
    if not isinstance(entries, list):
        raise ImpactError("observations must be {periods: [{label, applied, before, after}]}")
    by_label = {}
    for e in entries:
        if not isinstance(e, dict) or "label" not in e:
            raise ImpactError("every observed period needs a label")
        by_label[str(e["label"])] = e
    unknown = set(by_label) - {p["label"] for p in advice["periods"]}
    if unknown:
        raise ImpactError(f"no part of the day called {', '.join(repr(u) for u in sorted(unknown))} in the day plan")
    def unobserved(p):
        keep = all(p[o]["choice"] == "current" for o in OPTIONS)      # nothing was recommended there, so nothing to measure
        return {"label": p["label"], "outcome": "nothing_applied" if keep else "not_measured"}

    periods = [assess_period(p, by_label[p["label"]]) if p["label"] in by_label else unobserved(p) for p in advice["periods"]]
    counts = {}
    for r in periods:
        counts[r["outcome"]] = counts.get(r["outcome"], 0) + 1
    return {"name": (advice.get("meta") or {}).get("title") or advice.get("name"), "periods": periods, "counts": counts, "headline": headline(periods, counts)}


def headline(periods: list, counts: dict) -> str:
    judged = [r for r in periods if r["outcome"] in ("matches", "less_than_predicted", "no_change", "worse")]
    if not judged:
        if counts.get("different_traffic"):
            return "The traffic after the change was not like the traffic in the plan, so the counts cannot show whether it worked."
        return "Not enough counts yet to say whether the change worked."
    good = counts.get("matches", 0) + counts.get("less_than_predicted", 0)
    text = f"Waiting fell clearly in {good} of {len(judged)} measured periods"
    if counts.get("matches"):
        text += f", as predicted in {counts['matches']}"
    if counts.get("worse"):
        text += f"; it got worse in {counts['worse']}, so consider restoring the old timing there"
    return text + "."


OUTCOME_TEXT = {
    "matches": "Worked as predicted (or better)",
    "less_than_predicted": "Helped, but less than predicted",
    "no_change": "No clear change (with few or uneven counts a real improvement can be missed: try 10 or more)",
    "worse": "Got worse: consider restoring the old timing",
    "different_traffic": "Traffic was different from the plan, so this cannot be judged",
    "need_more_counts": "Need more counts",
    "nothing_applied": "The plan said to keep today's timing",
    "not_measured": "No counts given",
}
