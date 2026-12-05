"""The client report: one self-contained HTML page rendered from an advice dict (see traffic_drl.advisor).

No dependencies and no network: the chart is inline SVG and the styles are inline, so the file can be emailed,
archived or printed to PDF from any browser. The page leads with the recommendation, then states what was
assumed about the traffic, shows the evidence, says exactly what to apply and how to check it after rollout,
and ends with the limits and the method, so a reader can judge the claim without trusting the author.
"""

import html
from pathlib import Path

NAMES = {"fixed": "Fixed timer (current)", "rule": "Density rule"}
COLORS = {"fixed": "#8a8985", "rule": "#eb6834", "dqn": "#2a78d6"}   # same colours as the demo and report figures
CSS = """
:root{--ink:#1c1c1a;--muted:#5f5f5b;--line:#dcdcd6;--panel:#f6f6f2;--accent:#1e6b4a}
*{box-sizing:border-box}
body{font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:#fff;margin:0}
main{max-width:860px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:34px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
.sub{color:var(--muted);margin:0 0 20px}
.rec{background:var(--panel);border-left:6px solid var(--accent);padding:16px 20px;border-radius:6px}
.rec p{margin:4px 0}.rec .head{font-size:20px;font-weight:650}
.tag{display:inline-block;font-size:13px;padding:1px 8px;border-radius:10px;background:#fff;border:1px solid var(--line);color:var(--muted)}
table{border-collapse:collapse;width:100%;font-size:14.5px;margin:8px 0}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);font-weight:600}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
ul{margin:6px 0 6px 20px;padding:0}li{margin:3px 0}
.note{background:#fff7e6;border:1px solid #f0d9a6;border-radius:6px;padding:8px 12px;margin:8px 0;font-size:15px}
.muted{color:var(--muted);font-size:14px}code{background:var(--panel);padding:1px 5px;border-radius:4px;font-size:14px}
svg text{font:13px system-ui,sans-serif;fill:var(--ink)}
@media print{main{padding:0}h2{break-after:avoid}table,svg,.rec{break-inside:avoid}}
"""


def _e(x) -> str:
    return html.escape(str(x))


def _label(c: str) -> str:
    return NAMES.get(c, f"Learned controller ({c})" if c.startswith("dqn") else c)


def _color(c: str) -> str:
    return COLORS.get(c, COLORS["dqn"] if c.startswith("dqn") else "#666")


def chart_svg(evidence: list, recommended: str) -> str:
    """Horizontal bars of mean vehicles waiting with the 95% confidence interval, lower is better."""
    top = max(e["mean_waiting"] + (e["ci95"] if e["ci95"] == e["ci95"] else 0) for e in evidence) * 1.08 or 1.0
    left, width, row, pad = 190, 520, 38, 8
    h = len(evidence) * row + 34
    x = lambda v: left + width * v / top   # noqa: E731
    out = [f'<svg viewBox="0 0 {left + width + 60} {h}" width="100%" role="img" '
           f'aria-label="Mean vehicles waiting per controller with 95% confidence interval">']
    for i, e in enumerate(evidence):
        y = pad + i * row
        c, m = e["controller"], e["mean_waiting"]
        ci = e["ci95"] if e["ci95"] == e["ci95"] else 0.0
        bold = ' font-weight="700"' if c == recommended else ""
        out.append(f'<text x="{left - 8}" y="{y + 17}" text-anchor="end"{bold}>{_e(_label(c))}</text>')
        out.append(f'<rect x="{left}" y="{y}" width="{x(m) - left:.1f}" height="24" rx="3" fill="{_color(c)}"/>')
        out.append(f'<line x1="{x(max(m - ci, 0)):.1f}" x2="{x(m + ci):.1f}" y1="{y + 12}" y2="{y + 12}" stroke="#1c1c1a" stroke-width="2"/>')
        out.append(f'<text x="{x(m + ci) + 8:.1f}" y="{y + 17}">{m:.1f}</text>')
    out.append(f'<text x="{left}" y="{h - 6}" class="axis">vehicles waiting on average (lower is better; line = 95% confidence interval)</text>')
    out.append("</svg>")
    return "".join(out)


def _demand_table(ctx: dict) -> str:
    periods = ctx.get("periods")
    if not periods:
        return ""
    rows, t = [], 0.0
    for p in periods:
        rows.append(f"<tr><td>{t:g}–{t + p['minutes']:g} min</td>"
                    + "".join(f"<td class='n'>{p[a]:g}</td>" for a in ("east", "north", "west", "south")) + "</tr>")
        t += p["minutes"]
    return ("<table><tr><th>Period</th><th class='n'>East</th><th class='n'>North</th><th class='n'>West</th>"
            "<th class='n'>South</th></tr>" + "".join(rows) + "</table><p class='muted'>Vehicles per hour on each approach road.</p>")


def _assumptions(ctx: dict) -> str:
    if not ctx:
        return "<p class='muted'>The traffic assumptions were not recorded with this result.</p>"
    s = ctx.get("summary", {})
    mix = ctx.get("vehicle_mix") or {}
    mix_txt = ", ".join(f"{v:.0%} {k}" for k, v in mix.items()) or "not recorded"
    t = ctx.get("turns", {})
    turn_txt = (f"{t.get('left', 0):.0%} turn left and {t.get('right', 0):.0%} turn right"
                if t.get("left") or t.get("right") else "all vehicles go straight")
    load = (f" Peak load is {s['peak_load']:.2f}, where 1.0 is the most one lane per road can discharge."
            if "peak_load" in s else "")
    return (_demand_table(ctx) + f"<ul><li><b>Vehicle mix:</b> {_e(mix_txt)}.</li><li><b>Turning:</b> {_e(turn_txt)}.</li>"
            f"<li><b>Total:</b> about {s.get('vehicles', 0):.0f} vehicles over {s.get('minutes', 0):.0f} minutes.{_e(load)}</li></ul>")


def _settings(settings: dict) -> str:
    if not settings:
        return ""
    rows = "".join(f"<tr><td>{_e(k.replace('_', ' ').capitalize())}</td><td>{_e(v)}</td></tr>"
                   for k, v in settings.items() if k != "controller")
    return f"<p><b>{_e(settings.get('controller', ''))}</b></p><table>{rows}</table>"


def _evidence_table(evidence: list) -> str:
    rows = []
    for e in evidence:
        ref = e["controller"] == "fixed"
        p = e["p_welch"]
        change = "—" if ref else f"{e['change_vs_fixed_pct']:+.1f}%"
        if ref or p is None or p == "":
            p_txt = "—"
        else:
            p_txt = "<0.001" if p < 0.001 else f"{p:.3f}"
        verdict = "current practice" if ref else e["verdict"]
        rows.append(
            f"<tr><td>{_e(_label(e['controller']))}</td><td class='n'>{e['mean_waiting']:.1f} ± {e['ci95']:.1f}</td>"
            f"<td class='n'>{change}</td><td class='n'>{_e(p_txt)}</td>"
            f"<td class='n'>{e['wait_per_vehicle_s']:.1f}</td><td class='n'>{e['vehicles_per_hour']:.0f}</td>"
            f"<td class='n'>{e['switches']:.0f}</td><td>{_e(verdict)}</td></tr>")
    return ("<table><tr><th>Controller</th><th class='n'>Vehicles waiting</th><th class='n'>Change vs fixed</th>"
            "<th class='n'>p-value</th><th class='n'>Wait per vehicle (s)</th><th class='n'>Vehicles / hour</th>"
            "<th class='n'>Signal switches</th><th>Verdict</th></tr>" + "".join(rows) + "</table>")


def _baseline(b: dict) -> str:
    """The plan everything was compared with: the client's own, or the 40 s default."""
    if not b:
        return ""
    names = [" + ".join(p) for p in b["phases"]]
    rows = "".join(f"<tr><td>{_e(n)}</td><td>{g:g} s</td><td>{r:g} s</td></tr>"
                   for n, g, r in zip(names, b["green_seconds"], b["red_seconds"]))
    who = ("The junction's current timing plan, as you entered it" if b.get("given_by_client")
           else "A standard fixed timer (you did not enter your current plan, so this is an assumption: replace it with the real one)")
    return (f"<h2>The plan we compared against</h2><p>{_e(who)}. Cycle length {b['cycle_seconds']:g} s "
            f"including {len(names)} yellow clearances of 3 s.</p>"
            f"<table><tr><th>Phase (roads with green)</th><th>Green</th><th>Red wait</th></tr>{rows}</table>")


def render_report(advice: dict) -> str:
    ctx = advice.get("context", {})
    title = ctx.get("name") or advice.get("scenario", "junction")
    rec = advice["recommended"]
    n = advice["episodes"]
    reasons = "".join(f"<li>{_e(r)}</li>" for r in advice["reasons"])
    caveats = "".join(f"<li>{_e(c)}</li>" for c in advice["caveats"])
    notes = "".join(f"<div class='note'>{_e(c)}</div>" for c in advice["caveats"] if c not in _LIMIT_TEXT())
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Signal timing recommendation: {_e(title)}</title><style>{CSS}</style></head><body><main>
<h1>Signal timing recommendation</h1>
<p class="sub">Junction: {_e(title)} · {n} simulated runs per controller · generated by traffic-drl</p>
<div class="rec"><p class="head">{_e(advice['headline'])}</p>
<p><span class="tag">Confidence: {_e(advice['confidence'])}</span></p><ul>{reasons}</ul></div>
{notes}
<h2>What we assumed about your traffic</h2>{_assumptions(ctx)}
{_baseline(advice.get('baseline'))}
<h2>What we found</h2>
<p>Every controller was run on exactly the same simulated traffic, {n} times, on random seeds nobody tuned on. "Vehicles waiting"
counts vehicles halted at the junction plus any queueing to enter it, averaged over the run.</p>
{chart_svg(advice['evidence'], rec)}{_evidence_table(advice['evidence'])}
<p class="muted">A controller only counts as better when the difference is statistically significant (p &lt; 0.05) and at least 5% and 2 vehicles waiting.</p>
<h2>What to apply</h2>{_settings(advice.get('settings', {}))}
<h2>How to check it after rollout</h2>
<ul><li>Record vehicle counts per approach before the change and for at least two weeks after, at the same hours of the week.</li>
<li>Compare average queue length or time-in-junction against the simulated figures above. Treat a large gap as a reason to
re-run this analysis with the observed counts, not as a failure of either.</li>
<li>Keep the previous timing plan available so it can be restored immediately if conditions change.</li></ul>
<h2>Limits of this result</h2><ul>{caveats}</ul>
<h2>Method</h2>
<p class="muted">Simulator: SUMO. Controllers evaluated on identical traffic (same random seed per run, starting at {_e(advice.get('seed_base', 'n/a'))}).
Differences tested with Welch's t-test; the table reports mean ± 95% confidence interval. The reference is the fixed timer. A learned
controller is only recommended over the density rule if it beats the rule by the same test. Full per-run data: <code>compare_episodes.csv</code>.</p>
</main></body></html>"""


def _LIMIT_TEXT() -> set:
    from traffic_drl import advisor

    return set(advisor.ALL_LIMITS)


def write_report(advice: dict, path: str) -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(render_report(advice), encoding="utf-8")
    return str(path)


# ------------------------------------------------------------------------------------------------ day plan
def _greens(plan: dict, layout_phases: list) -> str:
    names = [" + ".join(p) for p in layout_phases]
    return "; ".join(f"{n} {g:g} s" for n, g in zip(names, plan["green_seconds"])) + f" (cycle {plan['cycle_seconds']:g} s)"


def _range(values) -> str:
    lo, hi = min(values), max(values)
    return f"{lo:g} s" if lo == hi else f"{lo:g} to {hi:g} s"


def render_day_report(advice: dict) -> str:
    """One page for a whole day: what to run in each period, what it is expected to save, and how to apply it."""
    from traffic_drl import layouts
    from traffic_drl.advisor import limits

    ph = layouts.LAYOUTS[advice["layout"]]
    ctx, s, rule = advice.get("context", {}), advice["summary"], advice["rule"]
    rows, evid, plans = [], [], []
    for p in advice["periods"]:
        r = p["rates"]
        traffic = f"E {r['east']:g} · N {r['north']:g} · W {r['west']:g} · S {r['south']:g}"
        wd, wi = p["without_detectors"], p["with_detectors"]
        if wd["choice"] == "retimed":
            plan = f"Re-time: {_greens(p['retimed'], ph)}"
        else:
            plan = "Keep the current plan"
        det = "Density rule" if wi["choice"] == "rule" else "Same as without detectors"
        rows.append(f"<tr><td><b>{_e(p['label'])}</b><br><span class='muted'>{_e(p.get('hours') or '')}</span></td>"
                    f"<td>{_e(traffic)}<br><span class='muted'>load {p['load']:.2f}</span></td><td>{_e(plan)}</td>"
                    f"<td class='n'>{wd['change_pct']:+.0f}%</td><td>{_e(det)}</td><td class='n'>{wi['change_pct']:+.0f}%</td></tr>")
        for label, name in (("current", "Current plan"), ("retimed", "Re-timed fixed plan"), ("rule", "Density rule")):
            if label in p["evidence"]:
                e = p["evidence"][label]
                ci = e.get("ci95")
                evid.append(f"<tr><td>{_e(p['label'])}</td><td>{name}</td>"
                            f"<td class='n'>{e['mean']:.1f}{' ± ' + format(ci, '.1f') if ci is not None else ''}</td>"
                            f"<td class='n'>{'—' if label == 'current' else format(e['change_pct'], '+.0f') + '%'}</td>"
                            f"<td>{_e(e['verdict'])}</td></tr>")
        for note in p.get("advisories", []):
            plans.append(f"<div class='note'><b>{_e(p['label'])}:</b> {_e(note)}</div>")
    short = [p["label"] for p in advice["periods"] if p["retimed"] and min(p["retimed"]["green_seconds"]) < 15]
    if short:
        plans.append("<div class='note'><b>Short greens:</b> the re-timed plan for " + _e(", ".join(short)) + " has a green under 15 s. "
                     "Where a road has a pedestrian crossing, each green must also be long enough to cross (about 13 s for a 7 m road); "
                     "pedestrians are not modelled here, so raise the minimum green before applying it.</div>")
    notes = "".join(plans)
    cur = {"green_seconds": advice["periods"][0]["current"]["green_seconds"], **{k: advice["periods"][0]["current"][k] for k in ("cycle_seconds", "red_seconds")}}
    who = "as you entered it" if advice.get("given_by_client") else "a standard 40 s timer (you did not enter your plan: this is an assumption)"
    weights = "weighted by the hours of each period" if s["weighted_by_hours"] else "all periods weighted equally"
    n = advice["episodes"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Signal timing plan for the day: {_e(advice['name'])}</title><style>{CSS}</style></head><body><main>
<h1>Signal timing plan for the day</h1>
<p class="sub">Junction: {_e(advice['name'])} · {len(advice['periods'])} periods · {n} simulated runs per option · generated by traffic-drl</p>
<div class="rec"><p class="head">{_e(advice['headline'])}</p><p><span class="tag">Confidence: {_e(advice['confidence'])}</span></p>
<ul><li>Average vehicles waiting across the day ({_e(weights)}): current plan {s['current']:.1f}, re-timed fixed plans {s['without_detectors']:.1f},
with the density rule where it is clearly better {s['with_detectors']:.1f}.</li>
<li>The re-timed plans are fixed times, so they can be programmed as a time-of-day schedule without any detector. The density rule needs a vehicle
detector on every approach.</li></ul></div>
{notes}
<h2>Recommended timing by time of day</h2>
<table><tr><th>Period</th><th>Vehicles per hour</th><th>Without detectors</th><th class="n">Waiting</th><th>With detectors</th><th class="n">Waiting</th></tr>{''.join(rows)}</table>
<p class="muted">"Waiting" is the change in average vehicles waiting against the current plan in that period (negative is better). A change only
counts when it is statistically significant (p &lt; 0.05) and at least 5% and 2 vehicles waiting.</p>
<h2>The plan we compared against</h2>
<p>The junction's current plan, {_e(who)}: {_e(_greens(cur, ph))}; each road waits {_range(cur['red_seconds'])} on red.</p>
<h2>The evidence, period by period</h2>
<table><tr><th>Period</th><th>Option</th><th class="n">Vehicles waiting</th><th class="n">Change</th><th>Verdict</th></tr>{''.join(evid)}</table>
<h2>What to apply</h2>
<ul><li><b>Without detectors:</b> enter the re-timed greens above as a time-of-day schedule, starting each plan at the start of its period.
Where the table says "keep the current plan", leave it as it is.</li>
<li><b>With detectors:</b> the density rule keeps the phase order, skips a road nobody is waiting on, holds each green for at least {rule['min']} s and at
most {rule['max']} s, and leaves a green early when its road has emptied (at most {rule['gap']} vehicle) or another road holds more than {rule['ratio']} times its
vehicles. The minimum, maximum and gap settings correspond to a standard vehicle-actuated controller; the "{rule['ratio']} times" test is custom logic that
an engineer would have to adapt to the controller in use.</li></ul>
<h2>How to check it after rollout</h2>
<ul><li>Count vehicles per approach and measure queue length for each period before the change and for at least two weeks after, at the same hours.</li>
<li>Compare with the simulated figures above. A large gap is a reason to re-run this analysis with the observed counts.</li>
<li>Keep the previous plan available so it can be restored immediately.</li></ul>
<h2>Limits of this result</h2><ul>{''.join(f'<li>{_e(c)}</li>' for c in limits(advice['layout']))}
<li>Each period is simulated on its own for 30 minutes with steady traffic; the changes between periods are not simulated.</li></ul>
<h2>Method</h2>
<p class="muted">Simulator: SUMO. For each period, candidate fixed plans (cycle {', '.join(str(c) for c in (60, 90, 120, 160))} s, green split in
proportion to each phase's traffic) were scored on {advice['tune_episodes']} selection runs and the best was kept if it beat the current plan; then the current plan,
that plan and the density rule were compared on {n} fresh runs on identical traffic. Differences tested with Welch's t-test; the table reports mean ± 95% confidence interval.</p>
</main></body></html>"""


def write_day_report(advice: dict, path: str) -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(render_day_report(advice), encoding="utf-8")
    return str(path)


def render_impact_report(result: dict) -> str:
    """One page: for each period, what the plan predicted, what the before/after counts show, and what to do."""
    from traffic_drl import impact

    rows = []
    for r in result["periods"]:
        pred = f"{r['predicted_change_pct']:+.0f}%" if "predicted_change_pct" in r else "—"
        obs = f"{r['observed_change_pct']:+.0f}%" if "observed_change_pct" in r else "—"
        counts = f"{r['mean_before']:.1f} → {r['mean_after']:.1f} ({r['n_before']} + {r['n_after']} counts)" if "mean_before" in r else (
            f"{r['n_before']} before, {r['n_after']} after" if "n_before" in r else "—")
        shift = f"<br><span class='muted'>traffic {r['demand_shift']:+.0%} against the plan</span>" if r.get("demand_shift") is not None else ""
        rows.append(f"<tr><td><b>{_e(r['label'])}</b></td><td class='n'>{pred}</td><td class='n'>{obs}</td><td>{_e(counts)}{shift}</td>"
                    f"<td>{_e(impact.OUTCOME_TEXT[r['outcome']])}</td></tr>")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Impact report: {_e(result.get('name') or '')}</title><style>{CSS}</style></head><body><main>
<h1>Impact report</h1>
<p class="sub">Junction: {_e(result.get('name') or '')} · compares what the simulation predicted with what was counted at the junction · generated by traffic-drl</p>
<div class="rec"><p class="head">{_e(result['headline'])}</p></div>
<h2>Period by period</h2>
<table><tr><th>Period</th><th class="n">Predicted change</th><th class="n">Counted change</th><th>Stopped vehicles per count, before → after</th><th>What it means</th></tr>{''.join(rows)}</table>
<p class="muted">Changes are in the average number of stopped vehicles (negative is better). Only the relative change is compared, because
real counts and a simulation differ in absolute terms. A change counts as clear only when it is unlikely to be luck (p &lt; 0.05) and at least
5% and {impact.MIN_ABS:g} vehicle. "As predicted" means it fell by at least the predicted amount minus {impact.TOLERANCE:g} percentage points.</p>
<h2>How to read this</h2>
<ul><li><b>Worked as predicted:</b> keep the new timing and re-check every few months, because traffic changes.</li>
<li><b>Helped, but less than predicted:</b> keep it, but the real junction differs from the simulation; consider re-running the day plan with
the counts you have now.</li>
<li><b>No clear change or got worse:</b> the plan's assumptions may not hold here (traffic, turning, vehicle mix, pedestrians, signal hardware).
Restore the old timing where it got worse and re-run the day plan with observed counts.</li>
<li><b>Traffic was different:</b> the before and after periods were not alike, so the comparison says nothing about the timing.</li></ul>
<h2>How the counts should be taken</h2>
<ul><li>Every few minutes, count the vehicles stopped at a red on all four roads together. Take at least {impact.MIN_COUNTS} counts before the
change and {impact.MIN_COUNTS} after (10 or more of each is better: with few or uneven counts a real improvement can be missed), at the same hours of the day and on similar days.</li>
<li>Allow a few days after the change for drivers to adjust, and avoid holidays and roadworks.</li></ul>
</main></body></html>"""


def write_impact_report(result: dict, path: str) -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(render_impact_report(result), encoding="utf-8")
    return str(path)
