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
.scroll{overflow-x:auto;max-width:100%}
.meta{display:flex;flex-wrap:wrap;gap:4px 20px;color:var(--muted);margin:0 0 20px}.meta b{color:var(--ink);font-weight:600}
.sign{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin:28px 0 0}.sign div{border-top:1px solid var(--ink);padding-top:4px;color:var(--muted);font-size:14px}
@media (max-width:560px){main{padding:20px 14px 48px}.sign{grid-template-columns:1fr}}
@media print{main{padding:0}h2{break-after:avoid}table,svg,.rec,.sign{break-inside:avoid}tr{break-inside:avoid}.scroll{overflow:visible}a{color:inherit;text-decoration:none}}
"""

VERDICT_WORDS = {"reference": "today's timing", "better": "clearly better", "small": "too small to matter",
                 "worse": "worse", "no clear difference": "no clear difference"}


def traffic_level(load: float) -> str:
    """Words for how full the junction is: load is the share of what one lane per road can discharge."""
    word = "light" if load < 0.3 else "moderate" if load < 0.6 else "busy" if load < 0.85 else "close to capacity"
    return f"{word} ({load * 100:.0f}% of capacity)"


def _table(head: list, rows: list) -> str:
    """A table in a box that scrolls sideways on a phone. A heading starting with "~" is right-aligned (numbers)."""
    ths = "".join('<th scope="col"%s>%s</th>' % (' class="n"' if h.startswith("~") else "", _e(h.lstrip("~"))) for h in head)
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % (ths, "".join(rows))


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
    roads = [a for a in ("east", "north", "west", "south") if a in periods[0]]
    for p in periods:
        rows.append(f"<tr><td>{t:g}–{t + p['minutes']:g} min</td>"
                    + "".join(f"<td class='n'>{p[a]:g}</td>" for a in roads) + "</tr>")
        t += p["minutes"]
    return ("<table><tr><th>Period</th>" + "".join(f"<th class='n'>{a.title()}</th>" for a in roads)
            + "</tr>" + "".join(rows) + "</table><p class='muted'>Vehicles per hour on each approach road.</p>")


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


def _meta_line(advice: dict) -> str:
    """Who and when, from the details the client typed in (all optional) and the date the plan was made."""
    meta = advice.get("meta") or {}
    bits = [("Junction", meta.get("title") or advice.get("name") or "")]
    if meta.get("prepared_by"):
        bits.append(("Prepared by", meta["prepared_by"]))
    if meta.get("created"):
        bits.append(("Date", meta["created"]))
    return "".join(f"<span>{_e(k)}: <b>{_e(v)}</b></span>" for k, v in bits if v)


def _tuning_section(advice: dict) -> str:
    """For the engineer: the smart timing's settings in each part of the day, and whether tuning them clearly helped."""
    if not advice.get("tune_rule"):
        return ""
    items = []
    for p in advice["periods"]:
        s, rt = p.get("rule_settings"), p.get("rule_tuning") or {}
        if not s:
            continue
        sets = f"shortest green {s['min']:g} s, longest green {s['max']:g} s, switch when another road has more than {s['ratio']:g} times the vehicles, road counts as empty at {s['gap']:g} or fewer"
        c = rt.get("confirm")
        if p.get("rule_tuned") and c:
            why = f"tuned for this traffic: {abs(100 * (c['tuned_mean'] - c['default_mean']) / max(c['default_mean'], 1e-9)):.0f}% less waiting than the standard settings on separate check runs"
        elif c:
            why = "the standard settings were kept: the tuned ones did not clearly beat them on separate check runs"
        else:
            why = "the standard settings were kept: no other setting helped on the trial runs"
        items.append(f"<li><b>{_e(p['label'])}:</b> {_e(sets)}. <span class='muted'>{_e(why)}.</span></li>")
    return ("<h2>Smart timing settings used</h2><p class='muted'>The settings were searched on trial runs and kept only if they beat the standard "
            "settings on a separate set of runs. The result in the table above was then measured on new runs that neither step saw.</p>"
            f"<ul>{''.join(items)}</ul>")


def render_day_report(advice: dict) -> str:
    """One page for a whole day: what to set in each part of the day, what it should save, and how to check it worked."""
    from traffic_drl import layouts
    from traffic_drl.advisor import limits

    ph = layouts.LAYOUTS[advice["layout"]]
    s, rule = advice["summary"], advice["rule"]
    rows, evid, plans = [], [], []
    for p in advice["periods"]:
        r = p["rates"]
        traffic = ", ".join(f"{a.title()} {r[a]:g}" for a in layouts.approaches_of(advice["layout"]))
        wd, wi = p["without_detectors"], p["with_detectors"]
        plan = f"Set greens: {_greens(p['retimed'], ph)}" if wd["choice"] == "retimed" else "Keep today's timing"
        sens = "Smart timing" if wi["choice"] == "rule" else "Same as the timer change"
        rows.append(f"<tr><td><b>{_e(p['label'])}</b><br><span class='muted'>{_e(p.get('hours') or '')}</span></td>"
                    f"<td>{_e(traffic)}<br><span class='muted'>Traffic level: {_e(traffic_level(p['load']))}</span></td><td>{_e(plan)}</td>"
                    f"<td class='n'>{_change(wd['change_pct'])}</td><td>{_e(sens)}</td><td class='n'>{_change(wi['change_pct'])}</td></tr>")
        for label, name in (("current", "Today's timing"), ("retimed", "Timer change"), ("rule", "Smart timing")):
            if label in p["evidence"]:
                e = p["evidence"][label]
                ci = e.get("ci95")
                evid.append(f"<tr><td>{_e(p['label'])}</td><td>{name}</td>"
                            f"<td class='n'>{e['mean']:.1f}{' (± ' + format(ci, '.1f') + ')' if ci else ''}</td>"
                            f"<td class='n'>{'' if label == 'current' else _change(e['change_pct'])}</td>"
                            f"<td>{_e(VERDICT_WORDS.get(e['verdict'], e['verdict']))}</td></tr>")
        for note in p.get("advisories", []):
            plans.append(f"<div class='note'><b>{_e(p['label'])}:</b> {_e(note)}</div>")
    floor = advice.get("min_green") or 15
    short = [p["label"] for p in advice["periods"] if p["retimed"] and min(p["retimed"]["green_seconds"]) < floor]
    if short:
        plans.append("<div class='note'><b>Short greens:</b> the new timing for " + _e(", ".join(short)) + f" has a green under {floor:g} s. "
                     "Where a road has a pedestrian crossing, each green must also be long enough to cross (about 13 s for a 7 m road); "
                     "pedestrians are not modelled here, so raise the minimum green before applying it.</div>")
    cur = {"green_seconds": advice["periods"][0]["current"]["green_seconds"], **{k: advice["periods"][0]["current"][k] for k in ("cycle_seconds", "red_seconds")}}
    who = "as you entered it" if advice.get("given_by_client") else "a standard 40 s timer (you did not enter your timing, so this is an assumption)"
    weights = "weighted by the hours of each part of the day" if s["weighted_by_hours"] else "all parts of the day counted equally"
    n = advice["episodes"]
    title = (advice.get("meta") or {}).get("title") or advice["name"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Signal timing plan for the day: {_e(title)}</title><style>{CSS}</style></head><body><main>
<h1>Signal timing plan for the day</h1>
<p class="meta">{_meta_line(advice)}<span>{len(advice['periods'])} parts of the day</span><span>{n} test runs per option</span></p>
<div class="rec"><p class="head">{_e(advice['headline'])}</p><p><span class="tag">How sure: {_e(advice['confidence'])}</span></p>
<ul><li>Average vehicles waiting across the day ({_e(weights)}): today's timing {s['current']:.1f}, timer change {s['without_detectors']:.1f},
smart timing where it clearly helps {s['with_detectors']:.1f}.</li>
<li>A timer change only needs the signal to run a different schedule at different hours, so no sensors are needed. Smart timing needs a vehicle
sensor on every road.</li>
<li>Every green in the timer change is at least {floor:g} s, and smart timing also holds each green at least {rule['min']:g} s, so people have time to cross.
Crossings themselves are not modelled.</li></ul></div>
{''.join(plans)}
<h2>Recommended timing for each part of the day</h2>
{_table(["Part of the day", "Vehicles per hour", "Without sensors (timer change)", "~Less waiting", "With sensors", "~Less waiting"], rows)}
<p class="muted">"Less waiting" is the change in average vehicles waiting compared with today's timing in that part of the day (a minus sign means fewer
vehicles waiting). A change is only counted when it is unlikely to be luck and is at least 5% and 2 vehicles.</p>
<h2>The timing we compared against</h2>
<p>Today's timing, {_e(who)}: {_e(_greens(cur, ph))}. Each road waits {_range(cur['red_seconds'])} on red.</p>
<h2>What to apply</h2>
<ul><li><b>Without sensors:</b> enter the new greens above as a schedule, starting each timing at the start of its part of the day.
Where the table says "keep today's timing", leave it as it is.</li>
<li><b>With sensors:</b> use smart timing in the parts of the day where the table shows it clearly helps.</li></ul>
<h2>How to check it after you apply it</h2>
<ul><li>Let the new timing run for at least a week. Then, at the same hours as before the change, count the vehicles stopped at a red on all the roads together, every few minutes.</li>
<li>Take at least 5 counts (10 or more is better) for each part of the day you changed, both before and after the change.</li>
<li>Enter the counts in the "Did it work?" tab to compare them with the figures above. A large gap is a reason to run this plan again with the counts you have now.</li>
<li>Keep the old timing available so it can be put back at once.</li></ul>
<h2>Limits of this result</h2><ul>{''.join(f'<li>{_e(c)}</li>' for c in limits(advice['layout']))}
<li>Each part of the day is simulated on its own for 30 minutes with steady traffic; the changes between parts of the day are not simulated.</li></ul>
<h2>The evidence, part of the day by part of the day</h2>
{_table(["Part of the day", "Option", "~Average vehicles waiting (± likely range)", "~Change", "Result"], evid)}
<h2>For the engineer: how this was worked out</h2>
<p class="muted">Simulator: SUMO. For each part of the day, fixed timings with a {', '.join(str(c) for c in (60, 90, 120, 160))} s round (green split in proportion to each
phase's traffic, never below {floor:g} s) were scored on {advice['tune_episodes']} trial runs and the best was kept if it beat today's timing. Then today's timing, that timing
and the density rule were compared on {n} new runs with identical traffic. Differences were tested with Welch's t-test (chance of luck below 0.05); the table shows
the mean with a 95% confidence interval. The density rule keeps the order of greens, skips a road nobody is waiting on, holds each green for at least {rule['min']:g} s
and at most {rule['max']:g} s, and ends a green early when its road has emptied (at most {rule['gap']} vehicle) or another road holds more than {rule['ratio']} times its
vehicles. The minimum, maximum and gap settings match a standard vehicle-actuated controller; the "{rule['ratio']} times" test is custom logic an engineer would have to
adapt to the controller in use.</p>
{_tuning_section(advice)}<h2>Review</h2>
<div class="sign"><div>Reviewed by (engineer)</div><div>Approved by</div><div>Date</div></div>
</main></body></html>"""


def _change(v: float) -> str:
    return "no change" if round(v) == 0 else f"{abs(round(v))}% {'less' if v < 0 else 'more'}"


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
<ul><li>Every few minutes, count the vehicles stopped at a red on all the roads together. Take at least {impact.MIN_COUNTS} counts before the
change and {impact.MIN_COUNTS} after (10 or more of each is better: with few or uneven counts a real improvement can be missed), at the same hours of the day and on similar days.</li>
<li>Allow a few days after the change for drivers to adjust, and avoid holidays and roadworks.</li></ul>
</main></body></html>"""


def write_impact_report(result: dict, path: str) -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(render_impact_report(result), encoding="utf-8")
    return str(path)
