"""Day plan: the decision functions without SUMO, the day spec validation, the report, and one small end-to-end run."""
import json
import shutil

import pytest

from traffic_drl import dayplan, intake, layouts, report

RATES = {"east": 100, "north": 400, "west": 100, "south": 400}


def test_webster_plan_sums_to_the_cycle_and_follows_traffic():
    greens = dayplan.webster_plan(RATES, "one_road_at_a_time", 120)
    assert len(greens) == 4
    assert sum(greens) + 3 * 4 == pytest.approx(120, abs=3)        # greens + yellows ~ cycle (rounding)
    assert greens[1] > greens[0] and greens[3] > greens[2]         # order east, north, west, south
    assert min(greens) >= dayplan.PEDESTRIAN_GREEN


def test_webster_plan_respects_the_floor_and_skips_cycles_that_cannot_fit_it():
    greens = dayplan.webster_plan({"east": 20, "north": 500, "west": 20, "south": 500}, "one_road_at_a_time", 120, min_green=15)
    assert min(greens) == 15 and greens[1] > 30
    assert dayplan.webster_plan(RATES, "one_road_at_a_time", 60, min_green=15) is None       # 4 x 15 s + 4 x 3 s > 60 s
    assert dayplan.webster_plan(RATES, "one_road_at_a_time", 60, min_green=8) is not None
    labels = [l for l, _ in dayplan.candidate_plans(RATES, "one_road_at_a_time", [40.0] * 4)]
    assert "cycle60" not in labels and labels


def test_webster_plan_pairs_has_two_phases():
    assert len(dayplan.webster_plan(RATES, "pairs", 90)) == 2


def test_webster_plan_all_zero_rates_is_even():
    greens = dayplan.webster_plan({a: 0 for a in RATES}, "one_road_at_a_time", 120)
    assert len(set(greens)) == 1


def test_candidates_skip_duplicates_and_the_current_plan():
    cands = dayplan.candidate_plans(RATES, "one_road_at_a_time", [40.0] * 4)
    plans = [tuple(g) for _, g in cands]
    assert len(plans) == len(set(plans)) and (40.0,) * 4 not in plans
    assert all(label.startswith("cycle") for label, _ in cands)


def test_recommend_period_keeps_current_when_nothing_is_clearly_better():
    vals = {"current": [10, 11, 10, 11, 10], "retimed": [10, 11, 10, 11, 10], "rule": [10, 11, 10, 11, 10]}
    rec = dayplan.recommend_period(vals)
    assert rec["without_detectors"]["choice"] == "current" and rec["with_detectors"]["choice"] == "current"
    assert rec["without_detectors"]["change_pct"] == 0.0


def test_recommend_period_retimed_then_rule_only_if_it_beats_retimed():
    vals = {"current": [30, 31, 29, 30, 30, 31], "retimed": [15, 16, 14, 15, 15, 16], "rule": [5, 6, 5, 6, 5, 6]}
    rec = dayplan.recommend_period(vals)
    assert rec["without_detectors"]["choice"] == "retimed"
    assert rec["with_detectors"]["choice"] == "rule"
    assert rec["with_detectors"]["change_pct"] < rec["without_detectors"]["change_pct"] < 0
    vals["rule"] = [15, 16, 14, 15, 15, 16]
    assert dayplan.recommend_period(vals)["with_detectors"]["choice"] == "retimed"


def test_recommend_period_without_a_retimed_plan():
    vals = {"current": [20, 21, 20, 21, 20], "rule": [5, 6, 5, 6, 5]}
    rec = dayplan.recommend_period(vals)
    assert rec["without_detectors"]["choice"] == "current" and rec["with_detectors"]["choice"] == "rule"


def _period(cur, no_det, with_det, hours=None):
    return {"weight_hours": hours, "evidence": {"current": {"mean": cur}},
            "without_detectors": {"mean": no_det}, "with_detectors": {"mean": with_det}}


def test_day_summary_weights_by_hours_when_all_have_them():
    s = dayplan.day_summary([_period(10, 5, 2, 1), _period(40, 20, 10, 3)])
    assert s["weighted_by_hours"] and s["current"] == pytest.approx(32.5)
    assert s["change_without_detectors_pct"] == pytest.approx(-50.0)


def test_day_summary_equal_weights_when_hours_missing():
    s = dayplan.day_summary([_period(10, 5, 2, 1), _period(40, 20, 10, None)])
    assert not s["weighted_by_hours"] and s["current"] == pytest.approx(25.0)


def test_headline_mentions_detectors_only_when_clearly_better():
    periods = [{"without_detectors": {"choice": "retimed"}}, {"without_detectors": {"choice": "current"}}]
    base = {"change_without_detectors_pct": -40.0, "change_with_detectors_pct": -42.0}
    assert "detectors" in dayplan.headline(periods, base, "preliminary", 8) and "with vehicle detectors" not in dayplan.headline(periods, base, "preliminary", 8)
    assert "with vehicle detectors" in dayplan.headline(periods, {**base, "change_with_detectors_pct": -70.0}, "firm", 100)
    keep = [{"without_detectors": {"choice": "current"}}]
    assert dayplan.headline(keep, base, "moderate", 30).startswith("Keep the current plan")


DAY = {"name": "d", "phases": "one_road_at_a_time", "current_plan": {"green_seconds": 40},
       "day": [{"label": "Night", "hours": "22:00-06:00", "demand": {"east": 40, "north": 60, "west": 40, "south": 60}},
               {"label": "Peak", "hours": "07:00-10:00", "demand": {"east": 200, "north": 400, "west": 200, "south": 400}}]}


def test_build_day_makes_one_scenario_per_period(tmp_path):
    built = intake.build_day(DAY, tmp_path)
    assert built["layout"] == "one_road_at_a_time" and built["fixed_plan"] == [40.0] * 4 and built["fixed_plan_given"]
    assert [p["label"] for p in built["periods"]] == ["Night", "Peak"]
    assert built["periods"][0]["weight_hours"] == pytest.approx(8) and built["periods"][1]["weight_hours"] == pytest.approx(3)
    assert built["periods"][1]["rates"]["north"] == 400


@pytest.mark.parametrize("mutate, text", [
    (lambda d: d.update(day=d["day"][:1]), "between 2 and"),
    (lambda d: d.update(day=d["day"] * 5), "between 2 and"),
    (lambda d: d.update(bogus=1), "unknown top-level"),
    (lambda d: d["day"][0].update(extra=1), "period 1"),
    (lambda d: d["day"][0].pop("demand"), "period 1"),
])
def test_build_day_rejects_bad_specs(tmp_path, mutate, text):
    spec = json.loads(json.dumps(DAY))
    mutate(spec)
    with pytest.raises(intake.SpecError, match=text):
        intake.build_day(spec, tmp_path)


def test_build_day_without_hours_has_no_weights(tmp_path):
    spec = json.loads(json.dumps(DAY))
    spec["day"][0].pop("hours")
    assert all(p["weight_hours"] is None for p in intake.build_day(spec, tmp_path)["periods"])


def _advice():
    cur = {"green_seconds": [40.0] * 4, "cycle_seconds": 172, "red_seconds": [129.0] * 4}
    ret = {"label": "cycle90", "green_seconds": [8.0, 25.0, 8.0, 25.0], "cycle_seconds": 90, "red_seconds": [50.0, 33.0, 50.0, 33.0]}
    ev = {"current": {"mean": 20.0, "ci95": 1.0, "verdict": "reference"},
          "retimed": {"mean": 10.0, "ci95": 1.0, "verdict": "better", "change_pct": -50.0},
          "rule": {"mean": 4.0, "ci95": 0.5, "verdict": "better", "change_pct": -80.0}}
    p = {"label": "Peak", "hours": "07:00-10:00", "weight_hours": 3.0, "rates": {"east": 1, "north": 2, "west": 1, "south": 2},
         "load": 0.5, "advisories": [], "current": cur, "retimed": ret, "tuning": [], "evidence": ev,
         "without_detectors": {"choice": "retimed", "mean": 10.0, "change_pct": -50.0},
         "with_detectors": {"choice": "rule", "mean": 4.0, "change_pct": -80.0}}
    summary = dayplan.day_summary([p])
    return {"name": "d", "layout": "one_road_at_a_time", "given_by_client": True, "episodes": 8, "tune_episodes": 3,
            "confidence": "preliminary", "rule": layouts.DEFAULT_RULES["one_road_at_a_time"], "periods": [p], "summary": summary,
            "context": {}, "headline": dayplan.headline([p], summary, "preliminary", 8)}


def test_day_report_renders_and_warns_about_short_greens():
    html = report.render_day_report(_advice())
    assert "Peak" in html and "129 s" in html and "129 to 129" not in html
    assert "Short greens" in html
    adv = _advice()
    adv["periods"][0]["retimed"]["green_seconds"] = [20.0] * 4
    assert "Short greens" not in report.render_day_report(adv)


def test_write_day_report_writes_a_file(tmp_path):
    path = report.write_day_report(_advice(), str(tmp_path / "sub" / "report.html"))
    assert path.endswith("report.html") and "Peak" in open(path).read()


def test_advise_day_needs_two_runs(tmp_path):
    with pytest.raises(ValueError, match="at least 2"):
        dayplan.advise_day({}, str(tmp_path), "x.yaml", episodes=1)


@pytest.mark.skipif(shutil.which("sumo") is None, reason="SUMO not installed")
def test_advise_day_end_to_end(tmp_path):
    built = intake.build_day(DAY, tmp_path / "built")
    advice = dayplan.advise_day(built, str(tmp_path / "out"), built["config_yaml"], episodes=2, tune_episodes=2, workers=2, log=lambda *_: None)
    assert len(advice["periods"]) == 2 and advice["confidence"] == "preliminary"
    for p in advice["periods"]:
        assert p["without_detectors"]["choice"] in ("current", "retimed")
        assert p["with_detectors"]["choice"] in ("current", "retimed", "rule")
    assert (tmp_path / "out" / "day_advice.json").exists()


@pytest.mark.parametrize("text,ok", [("07:00-10:00", True), ("22:00-06:00", True), ("00:00-24:00", True), ("5:30-9:15", True),
                                     ("25:00-26:00", False), ("07:60-10:00", False), ("10:00-10:00", False), ("10:00-09:00", False),
                                     ("24:30-02:00", False), ("banana", False), ("22-6", False)])
def test_hours_must_be_real_times_of_day(text, ok):
    assert (intake._hours(text) is not None) is ok


def test_build_day_rejects_unusable_hours(tmp_path):
    spec = {**DAY, "day": [{**DAY["day"][0], "hours": "25:00-26:00"}, DAY["day"][1]]}
    with pytest.raises(intake.SpecError, match="not usable"):
        intake.build_day(spec, tmp_path)


def test_effective_rule_applies_the_pedestrian_floor_to_the_reported_rule():
    r = dayplan.effective_rule("one_road_at_a_time", 15.0)
    assert r["min"] == 15 and r["max"] == 90 and r["ratio"] == 4
    assert dayplan.effective_rule("pairs", 15.0)["min"] == 15 and dayplan.effective_rule("pairs", 3.0)["min"] == 5


def test_day_report_has_header_details_signoff_and_plain_wording():
    adv = _advice()
    adv["rule"] = dayplan.effective_rule(adv["layout"], 15.0)
    adv["meta"] = {"title": "Tinkune junction", "prepared_by": "A. Sharma", "created": "2026-12-06"}
    html = report.render_day_report(adv)
    assert "Tinkune junction" in html and "A. Sharma" in html and "2026-12-06" in html and "Reviewed by" in html
    assert "my_day" not in html and "p &lt; 0.05" not in html and 'scope="col"' in html
    assert "at least 15 s" in html
