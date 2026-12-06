"""Impact report: did the applied timing do what the day plan predicted? Pure decisions, the CLI and the web endpoint."""
import json

import pytest
import yaml

from traffic_drl import cli, impact

RATES = {"east": 100, "north": 200, "west": 100, "south": 200}


def _period(label="Peak", nd=-50.0, wd=-70.0, nd_choice="retimed", wd_choice="rule"):
    return {"label": label, "rates": RATES,
            "without_detectors": {"choice": nd_choice, "change_pct": nd}, "with_detectors": {"choice": wd_choice, "change_pct": wd}}


BEFORE = [14, 12, 15, 13, 16, 14]


def _obs(after, **kw):
    return {"label": "Peak", "applied": "without_detectors", "before": BEFORE, "after": after, **kw}


def test_matches_when_waiting_falls_as_predicted():
    r = impact.assess_period(_period(), _obs([7, 6, 8, 7, 7, 6]))
    assert r["outcome"] == "matches" and r["observed_change_pct"] < -45 and r["predicted_change_pct"] == -50


def test_matches_when_better_than_predicted():
    assert impact.assess_period(_period(nd=-30), _obs([3, 4, 3, 4, 3, 4]))["outcome"] == "matches"


def test_helped_but_less_than_predicted():
    r = impact.assess_period(_period(nd=-60), _obs([10, 9, 11, 10, 9, 10]))        # about -29%, predicted -60%
    assert r["outcome"] == "less_than_predicted" and r["verdict"] == "better"


def test_no_clear_change_and_worse():
    assert impact.assess_period(_period(), _obs([14, 13, 15, 12, 16, 14]))["outcome"] == "no_change"
    assert impact.assess_period(_period(), _obs([22, 21, 24, 23, 22, 25]))["outcome"] == "worse"


def test_too_few_counts_is_not_judged():
    r = impact.assess_period(_period(), _obs([7, 6]))
    assert r["outcome"] == "need_more_counts" and r["n_after"] == 2


def test_keep_current_is_nothing_to_check():
    p = _period(nd_choice="current", nd=0.0)
    assert impact.assess_period(p, _obs([7] * 6))["outcome"] == "nothing_applied"


def test_with_detectors_uses_its_own_prediction():
    r = impact.assess_period(_period(), {"label": "Peak", "applied": "with_detectors", "before": BEFORE, "after": [4, 3, 4, 5, 4, 3]})
    assert r["predicted_change_pct"] == -70 and r["outcome"] == "matches"


def test_different_traffic_blocks_the_verdict():
    same = impact.assess_period(_period(), _obs([7, 6, 8, 7, 7, 6], total_vehicles_per_hour_after=620))     # plan assumed 600
    assert same["outcome"] == "matches" and same["demand_shift"] == pytest.approx(0.0333, abs=1e-3)
    busier = impact.assess_period(_period(), _obs([7, 6, 8, 7, 7, 6], total_vehicles_per_hour_after=900))
    assert busier["outcome"] == "different_traffic"
    per_road = impact.assess_period(_period(), _obs([7, 6, 8, 7, 7, 6], vehicles_per_hour_after={"east": 300, "north": 600, "west": 300, "south": 600}))
    assert per_road["outcome"] == "different_traffic"


@pytest.mark.parametrize("obs, text", [
    ({"applied": "nope", "before": BEFORE, "after": BEFORE}, "applied"),
    ({"before": ["x"] * 5, "after": BEFORE}, "not a number"),
    ({"before": [-1] * 5, "after": BEFORE}, "between 0 and 1000"),
    ({"before": "12 11", "after": BEFORE}, "list of counts"),
])
def test_bad_observations_are_rejected(obs, text):
    with pytest.raises(impact.ImpactError, match=text):
        impact.assess_period(_period(), {"label": "Peak", **obs})


def test_parse_counts_accepts_commas_spaces_and_lines():
    assert impact.parse_counts("12, 9; 15\n11  8") == [12, 9, 15, 11, 8]
    assert impact.parse_counts("") == []
    with pytest.raises(impact.ImpactError):
        impact.parse_counts("12, abc")


def test_assess_covers_every_period_and_summarises():
    advice = {"name": "d", "periods": [_period("Peak"), _period("Night", nd_choice="current", nd=0.0, wd_choice="current", wd=0.0), _period("Midday")]}
    res = impact.assess(advice, {"periods": [_obs([7, 6, 8, 7, 7, 6])]})
    assert [p["outcome"] for p in res["periods"]] == ["matches", "nothing_applied", "not_measured"]
    assert res["counts"]["matches"] == 1 and "1 of 1 measured" in res["headline"]
    with pytest.raises(impact.ImpactError, match="no part of the day called"):
        impact.assess(advice, {"periods": [{"label": "Dawn", "before": BEFORE, "after": BEFORE}]})
    with pytest.raises(impact.ImpactError):
        impact.assess(advice, {"nope": 1})


def test_headline_flags_a_period_that_got_worse():
    advice = {"name": "d", "periods": [_period("Peak")]}
    res = impact.assess(advice, {"periods": [_obs([22, 21, 24, 23, 22, 25])]})
    assert "got worse in 1" in res["headline"]
    assert "Not enough counts" in impact.assess(advice, {"periods": []})["headline"]


def test_cli_writes_report_and_json(tmp_path, capsys):
    advice = {"name": "d", "periods": [_period("Peak")]}
    (tmp_path / "a.json").write_text(json.dumps(advice))
    (tmp_path / "o.yaml").write_text(yaml.safe_dump({"periods": [_obs([7, 6, 8, 7, 7, 6])]}))
    code = cli.main(["impact", "--advice", str(tmp_path / "a.json"), "--observed", str(tmp_path / "o.yaml"), "--out", str(tmp_path / "r.html")])
    assert code == 0 and "Worked as predicted" in capsys.readouterr().out
    page = (tmp_path / "r.html").read_text()
    assert "Impact report" in page and "Peak" in page and json.loads((tmp_path / "r.json").read_text())["counts"]["matches"] == 1


def test_cli_reports_bad_input(tmp_path, capsys):
    (tmp_path / "a.json").write_text(json.dumps({"name": "d", "periods": [_period("Peak")]}))
    (tmp_path / "o.yaml").write_text(yaml.safe_dump({"periods": [{"label": "Dawn", "before": [1], "after": [1]}]}))
    assert cli.main(["impact", "--advice", str(tmp_path / "a.json"), "--observed", str(tmp_path / "o.yaml")]) == 2
    assert "no part of the day called" in capsys.readouterr().err
    assert cli.main(["impact", "--advice", str(tmp_path / "missing.json"), "--observed", str(tmp_path / "o.yaml")]) == 2


def test_web_endpoint(tmp_path, monkeypatch):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from traffic_drl import training_job as tj
    from traffic_drl.web.server import create_app

    monkeypatch.setenv("TRAFFIC_DRL_HOME", str(tmp_path))
    out = tj.workspace() / "web" / "days" / "abc123" / "out"
    out.mkdir(parents=True)
    (out / "day_advice.json").write_text(json.dumps({"name": "d", "periods": [_period("Peak")]}))
    body = {"periods": [{"label": "Peak", "before": "14 12 15 13 16 14", "after": "7, 6, 8, 7, 7, 6", "total_vehicles_per_hour_after": 600},
                        {"label": "Peak", "before": "", "after": ""}]}
    with TestClient(create_app()) as c:
        r = c.post("/api/day/abc123/impact", json={"periods": body["periods"][:1]})
        assert r.status_code == 200 and r.json()["periods"][0]["outcome"] == "matches"
        assert c.get(r.json()["report_url"]).status_code == 200
        assert c.post("/api/day/abc123/impact", json={"periods": [{"label": "Peak", "before": "1 2", "after": "x"}]}).status_code == 422
        assert c.post("/api/day/zzz/impact", json={"periods": []}).status_code == 404
        assert c.post("/api/day/abc123/impact", json={"periods": [body["periods"][1]]}).json()["counts"] == {"not_measured": 1}


def test_all_zero_counts_before_are_rejected():
    advice = {"name": "d", "periods": [_period("Peak")]}
    with pytest.raises(impact.ImpactError, match="every count before the change is 0"):
        impact.assess(advice, {"periods": [_obs([1, 2, 3, 4, 5], before=[0, 0, 0, 0, 0])]})


def test_headline_names_different_traffic_when_that_is_why_nothing_was_judged():
    advice = {"name": "d", "periods": [_period("Peak")]}
    obs = _obs([7, 6, 8, 7, 7, 6])
    obs["total_vehicles_per_hour_after"] = 5000
    res = impact.assess(advice, {"periods": [obs]})
    assert res["periods"][0]["outcome"] == "different_traffic"
    assert "not like the traffic in the plan" in res["headline"]


def test_cli_impact_reads_a_spreadsheet_of_counts(tmp_path, capsys):
    import json

    from traffic_drl import cli

    advice = {"name": "d", "periods": [_period("Peak")]}
    (tmp_path / "advice.json").write_text(json.dumps(advice))
    rows = ["part of the day,before,after"] + [f"Peak,{b},{a}" for b, a in zip([14, 12, 15, 13, 16, 14], [7, 6, 8, 7, 7, 6])]
    (tmp_path / "counts.csv").write_text("\n".join(rows) + "\n")
    code = cli.main(["impact", "--advice", str(tmp_path / "advice.json"), "--observed", str(tmp_path / "counts.csv"), "--out", str(tmp_path / "r.html")])
    assert code == 0 and "as predicted" in capsys.readouterr().out
    (tmp_path / "bad.csv").write_text("part of the day,before,after\nPeak,x,1\n")
    assert cli.main(["impact", "--advice", str(tmp_path / "advice.json"), "--observed", str(tmp_path / "bad.csv"), "--out", str(tmp_path / "r2.html")]) == 2
    assert "not a number" in capsys.readouterr().err


def test_cli_import_traffic_writes_a_spec_that_advise_day_can_read(tmp_path, capsys):
    import yaml

    from traffic_drl import cli, intake

    (tmp_path / "t.csv").write_text("part of the day,hours,east,north,west,south\nNight,22:00-06:00,40,60,40,60\nPeak,07:00-10:00,200,400,200,400\n")
    assert cli.main(["import-traffic", "--table", str(tmp_path / "t.csv"), "--name", "kt", "--out", str(tmp_path / "spec.yaml")]) == 0
    spec = yaml.safe_load((tmp_path / "spec.yaml").read_text())
    assert spec["name"] == "kt" and len(spec["day"]) == 2 and intake.build_day(spec, tmp_path / "built")["periods"][0]["weight_hours"] == 8
    assert cli.main(["import-traffic", "--table", str(tmp_path / "t.csv"), "--name", "bad name", "--out", str(tmp_path / "x.yaml")]) == 2
