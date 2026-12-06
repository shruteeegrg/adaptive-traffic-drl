"""Charts for the poster, drawn as inline SVG from the saved results (docs/evidence/*.json)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXED, RULE, DQN, GOOD, BAD, INK, MUTED = "#8a8985", "#eb6834", "#2a78d6", "#16a34a", "#dc2626", "#0f172a", "#475569"
SCENARIOS = ["Balanced", "Morning rush", "Tidal swing", "Near capacity", "Quiet period"]
PAIR = {"Balanced": "generalist", "Morning rush": "dqh_r8", "Tidal swing": "generalist", "Near capacity": "dqh_r8", "Quiet period": "generalist"}
NAMES = {"generalist": "All-round agent", "dqh_r8": "Uneven roads agent (8 to 1)", "dqh_r4": "Uneven roads agent (4 to 1)",
         "dqh_r2": "Uneven roads agent (2 to 1)", "dqk_tidal": "Kathmandu tidal agent", "dqk_rush": "Kathmandu rush agent",
         "dqk_peak": "Kathmandu peak agent", "dqfd_tidal": "Tidal-flow agent", "dqfd_rush": "Rush-hour agent", "gen": "Early all-round agent"}
ORDER = ["generalist", "dqh_r8", "dqk_tidal", "dqk_rush", "dqk_peak", "dqh_r2"]


def load():
    m = json.loads((ROOT / "docs/evidence/agent_by_scenario_matrix.json").read_text())
    c = json.loads((ROOT / "docs/evidence/agent_by_scenario_confirm.json").read_text())
    first = {}
    for k, v in m.items():
        sc, ag = k.split("|"); first[(sc, ag.replace("model:", ""))] = v
    second = {(sc, ag): v for sc, ag, v in c if "error" not in v}
    return first, second


def paired_means():
    first, second = load(); out = {}
    for sc in SCENARIOS:
        a, b = first[(sc, PAIR[sc])], second[(sc, PAIR[sc])]
        out[sc] = {k: (a[k] + b[k]) / 2 for k in ("fixed", "rule", "dqn")}
    return out


def fmt(v):
    return f"{v:.1f}" if v < 100 else f"{v:.0f}"


def result_bars():
    d = paired_means(); W, rowh, left = 1500, 34, 20; barmax = 760
    y = 0; o = []
    for sc in SCENARIOS:
        v = d[sc]
        o.append(f'<text x="{left}" y="{y + 28}" class="g-title">{sc}</text><text x="{left + 300}" y="{y + 28}" class="g-sub">{NAMES[PAIR[sc]]} · fixed timer: {fmt(v["fixed"])} waiting</text>')
        y += 42
        for key, color, label in (("rule", RULE, "Density rule"), ("dqn", DQN, "Deep Q-Learning agent")):
            w = max(v[key] / v["fixed"] * barmax, 4)
            pct = f'{(v[key] / v["fixed"] - 1) * 100:+.0f}%'.replace("-", "−")
            o.append(f'<rect x="{left + 400}" y="{y}" width="{w:.1f}" height="{rowh - 6}" rx="5" fill="{color}"/>'
                     f'<text x="{left + 388}" y="{y + 23}" text-anchor="end" class="g-lab">{label}</text>'
                     f'<text x="{left + 400 + w + 12:.1f}" y="{y + 24}" class="g-val{" b" if key == "dqn" else ""}">{fmt(v[key])}'
                     f'<tspan class="g-pct" dx="12">{pct}</tspan></text>')
            y += rowh
        y += 14
    return f'<svg viewBox="0 0 {W} {y}" class="chart" role="img" aria-label="Vehicles waiting for each controller in five scenarios">{"".join(o)}</svg>', y


def heatmap():
    first, _ = load(); W = 1500; left, top, cw, ch = 600, 84, 168, 46
    o = []
    for j, sc in enumerate(SCENARIOS):
        cx = left + j * cw + cw / 2
        w1, _, w2 = sc.partition(" ")
        o.append(f'<text x="{cx}" y="{top - 40}" text-anchor="middle" class="h-col">{w1}</text><text x="{cx}" y="{top - 12}" text-anchor="middle" class="h-col">{w2}</text>')
    rows = [("Fixed timer", "fixed"), ("Density rule", "rule")] + [(NAMES[a], a) for a in ORDER]
    y = top
    for name, key in rows:
        ref = key in ("fixed", "rule")
        o.append(f'<text x="{left - 20}" y="{y + 32}" text-anchor="end" class="h-row{" ref" if ref else ""}">{name}</text>')
        for j, sc in enumerate(SCENARIOS):
            x = left + j * cw
            ev = first[(sc, "generalist")]
            val = ev[key] if ref else first[(sc, key)]["dqn"]
            rule = ev["rule"]; rel = (val - rule) / rule if rule else 0
            if ref:
                fill = "#e2e8f0" if key == "fixed" else "#fde3d6"; txt = INK
            else:
                t = max(-0.25, min(0.25, rel)) / 0.25
                fill = f"rgba(22,163,74,{0.18 + 0.62 * -t:.2f})" if t < 0 else f"rgba(220,38,38,{0.12 + 0.55 * t:.2f})"
                txt = INK
            star = (not ref) and PAIR[sc] == key
            o.append(f'<rect x="{x + 4}" y="{y + 4}" width="{cw - 8}" height="{ch - 8}" rx="6" fill="{fill}"'
                     f'{" stroke=" + chr(34) + INK + chr(34) + " stroke-width=" + chr(34) + "4" + chr(34) if star else ""}/>'
                     f'<text x="{x + cw / 2}" y="{y + 32}" text-anchor="middle" class="h-cell{" b" if star else ""}">{fmt(val)}</text>')
        y += ch + (10 if key == "rule" else 0)
    return f'<svg viewBox="0 0 {W} {y + 10}" class="chart" role="img" aria-label="Vehicles waiting for every agent in every scenario">{"".join(o)}</svg>'


def pipeline():
    return '''<svg viewBox="0 0 1500 250" class="chart" role="img" aria-label="How the agent controls the signal">
<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#334155"/></marker></defs>
<g><rect x="10" y="10" width="330" height="150" rx="20" fill="#e8eef7" stroke="#334155" stroke-width="4"/>
<text x="175" y="68" text-anchor="middle" class="d-t">Junction</text><text x="175" y="106" text-anchor="middle" class="d-s">SUMO simulation</text><text x="175" y="140" text-anchor="middle" class="d-s">mixed fleet, turns</text></g>
<g><rect x="585" y="10" width="330" height="150" rx="20" fill="#dbeafe" stroke="#2a78d6" stroke-width="5"/>
<text x="750" y="68" text-anchor="middle" class="d-t">Q-network</text><text x="750" y="106" text-anchor="middle" class="d-s">15 → 64 → 64 → 2</text><text x="750" y="140" text-anchor="middle" class="d-s">NumPy only</text></g>
<g><rect x="1160" y="10" width="330" height="150" rx="20" fill="#e8eef7" stroke="#334155" stroke-width="4"/>
<text x="1325" y="68" text-anchor="middle" class="d-t">Signal</text><text x="1325" y="106" text-anchor="middle" class="d-s">N+S green or</text><text x="1325" y="140" text-anchor="middle" class="d-s">E+W green</text></g>
<path d="M340 85H575" stroke="#334155" stroke-width="5" fill="none" marker-end="url(#ar)"/><text x="458" y="58" text-anchor="middle" class="d-a">state s</text>
<path d="M915 85H1150" stroke="#334155" stroke-width="5" fill="none" marker-end="url(#ar)"/><text x="1032" y="58" text-anchor="middle" class="d-a">action a</text>
<path d="M1325 160V205H175V170" stroke="#334155" stroke-width="5" fill="none" marker-end="url(#ar)"/><text x="750" y="238" text-anchor="middle" class="d-a">vehicles move, queues change, reward r</text>
</svg>'''


def network():
    layers = [("Input", 15, 5, "state s (15 numbers)"), ("Hidden 1", 64, 6, "64 units, ReLU"), ("Hidden 2", 64, 6, "64 units, ReLU"), ("Output", 2, 2, "Q(s, N+S) and Q(s, E+W)")]
    xs = [170, 560, 950, 1330]; o = []
    def ys(n):
        gap = 34; top = 100 - (n - 1) * gap / 2; return [top + i * gap for i in range(n)]
    pts = [ys(l[2]) for l in layers]
    for k in range(3):
        for y1 in pts[k]:
            for y2 in pts[k + 1]:
                o.append(f'<line x1="{xs[k]}" y1="{y1:.0f}" x2="{xs[k + 1]}" y2="{y2:.0f}" stroke="#94a3b8" stroke-width="1.5" opacity=".5"/>')
    cols = ["#334155", "#2a78d6", "#2a78d6", "#16a34a"]
    for k, (name, n, shown, cap) in enumerate(layers):
        for y in pts[k]:
            o.append(f'<circle cx="{xs[k]}" cy="{y:.0f}" r="14" fill="{cols[k]}"/>')
        o.append(f'<text x="{xs[k]}" y="222" text-anchor="middle" class="n-t">{name}</text>')
        o.append(f'<text x="{xs[k]}" y="260" text-anchor="middle" class="n-s">{cap}</text>')
    return f'<svg viewBox="0 0 1500 275" class="chart" role="img" aria-label="Network with 15 inputs, two hidden layers of 64 and 2 outputs">{"".join(o)}</svg>'
