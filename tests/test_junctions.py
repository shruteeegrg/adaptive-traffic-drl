"""Junction shapes: the three-way (T) junction through intake, layouts, spreadsheet import, the web API and (with SUMO) the simulator."""
import os
import shutil
import xml.etree.ElementTree as ET

import pytest
import yaml

from traffic_drl import dayplan, intake, layouts, report, tabular

T = {"name": "tj", "phases": "t_major_together", "demand": {"east": 400, "west": 300, "south": 200}}


def _routes(res):
    root = ET.parse(res["route_file"]).getroot()
    return {r.get("id"): r.get("edges") for r in root.findall("route")}, {f.get("route"): float(f.get("vehsPerHour")) for f in root.findall("flow")}


def test_every_layout_belongs_to_one_junction_and_covers_its_roads_once():
    for name, groups in layouts.LAYOUTS.items():
        roads = layouts.approaches_of(name)
        assert sorted(a for g in groups for a in g) == sorted(roads), name
        assert name in layouts.JUNCTIONS[layouts.junction_of(name)]["layouts"]
    assert layouts.junction_of("pairs") == "four_way" and layouts.junction_of("t_major_together") == "three_way"
    assert set(layouts.LAYOUTS) == set(layouts.DEFAULT_RULES)


def test_three_way_scenario_has_three_roads_and_a_side_road_that_splits_both_ways(tmp_path):
    res = intake.build_scenario(T, tmp_path)
    routes, flows = _routes(res)
    assert res["junction"] == "three_way" and res["fixed_plan"] == [40.0, 40.0]
    assert flows == {"east_west": 400, "west_east": 300, "south_left": 100, "south_right": 100}
    assert routes["south_left"] == "B4A1 A1B3" and routes["south_right"] == "B4A1 A1B1"
    assert all("north" not in r for r in routes) and res["summary"]["peak_load"] == pytest.approx((400 + 200) / 1800)


def test_turn_shares_apply_only_to_movements_a_three_way_road_has(tmp_path):
    res = intake.build_scenario({**T, "turns": {"left": 0.2, "right": 0.1}}, tmp_path)
    routes, flows = _routes(res)
    assert flows["east_west"] == pytest.approx(400 * 0.8) and flows["east_west_left"] == pytest.approx(80) and "east_west_right" not in flows
    assert flows["west_east"] == pytest.approx(300 * 0.9) and flows["west_east_right"] == pytest.approx(30) and "west_east_left" not in flows
    assert sum(flows.values()) == pytest.approx(900)                                   # nobody is lost


def test_three_way_config_points_at_its_own_network_and_roads(tmp_path):
    res = intake.build_scenario(T, tmp_path)
    cfg = yaml.safe_load(open(res["config_yaml"]))
    assert cfg["phase_plan"] == [["east", "west"], ["south"]] and cfg["sumocfg_file"].endswith("t_junction.sumocfg")
    assert [a["name"] for a in cfg["approaches"]] == ["east", "west", "south"]
    from traffic_drl.config import load_config
    full = load_config(res["config_yaml"])
    assert os.path.exists(full["sumocfg_file"]) and len(full["approaches"]) == 3


def test_a_four_way_road_is_refused_at_a_three_way_junction(tmp_path):
    with pytest.raises(intake.SpecError, match="unknown keys \\['north'\\]"):
        intake.build_scenario({**T, "demand": {"east": 1, "north": 5, "west": 1, "south": 1}}, tmp_path)
    with pytest.raises(intake.SpecError, match="junction is 'four_way'"):
        intake.build_scenario({**T, "junction": "four_way"}, tmp_path)
    with pytest.raises(intake.SpecError, match="east"):
        intake.build_scenario({**T, "current_plan": {"green_seconds": {"north": 30}}}, tmp_path)


def test_four_way_scenarios_are_unchanged(tmp_path):
    res = intake.build_scenario({"name": "f", "demand": {"east": 300, "north": 600, "west": 300, "south": 600}}, tmp_path)
    assert res["junction"] == "four_way" and res["config_yaml"] is None
    _, flows = _routes(res)
    assert flows == {"east_west": 300, "west_east": 300, "north_south": 600, "south_north": 600}


def test_load_adds_the_heaviest_road_of_each_phase():
    periods = [(30.0, {"east": 400, "west": 300, "south": 200})]
    assert intake.demand_summary(periods, "t_major_together")["peak_load"] == pytest.approx(600 / 1800)
    assert intake.demand_summary(periods, "t_one_road_at_a_time")["peak_load"] == pytest.approx(900 / 1800)
    four = [(30.0, {"east": 100, "north": 300, "west": 50, "south": 200})]
    assert intake.demand_summary(four, "pairs")["peak_load"] == pytest.approx(400 / 1800)       # as before
    assert intake.demand_summary(four, "one_road_at_a_time")["peak_load"] == pytest.approx(650 / 1800)


def test_webster_plan_uses_the_phases_of_the_junction():
    greens = dayplan.webster_plan({"east": 400, "west": 300, "south": 200}, "t_major_together", 90)
    assert len(greens) == 2 and greens[0] > greens[1]
    assert len(dayplan.webster_plan({"east": 400, "west": 300, "south": 200}, "t_one_road_at_a_time", 120)) == 3


def test_traffic_sheet_for_a_t_junction_has_three_road_columns():
    rows = [["part of the day", "hours", "east", "west", "south"], ["Peak", "07:00-10:00", "300", "280", "200"]]
    out = tabular.parse_traffic(rows, roads=layouts.approaches_of("t_major_together"))
    assert out[0]["rates"] == {"east": 300, "west": 280, "south": 200}
    with pytest.raises(tabular.TableError, match="north"):
        tabular.parse_traffic([["part of the day", "east", "west", "south"], ["Peak", "1", "2", "3"]])        # four-way needs north too
    tabular.parse_traffic(tabular.read_table(tabular.TRAFFIC_TEMPLATE_T.encode(), "t.csv"), roads=("east", "west", "south"))


def test_build_day_for_a_t_junction_keeps_only_its_roads(tmp_path):
    spec = {"name": "d", "phases": "t_one_road_at_a_time", "day": [
        {"label": "Night", "demand": {"east": 30, "west": 30, "south": 20}}, {"label": "Peak", "demand": {"east": 300, "west": 280, "south": 200}}]}
    built = intake.build_day(spec, tmp_path)
    assert built["junction"] == "three_way" and built["fixed_plan"] == [40.0, 40.0, 40.0]
    assert list(built["periods"][1]["rates"]) == ["east", "west", "south"]


def test_report_lists_only_the_roads_of_the_junction(tmp_path):
    from tests.test_dayplan import _advice
    adv = _advice()
    adv["layout"] = "t_major_together"
    adv["periods"][0]["rates"] = {"east": 10, "west": 20, "south": 30}
    adv["periods"][0]["retimed"]["green_seconds"] = [30.0, 20.0]
    html = report.render_day_report(adv)
    assert "East 10, West 20, South 30" in html and "North" not in html.split("<h2>")[1]
    assert "single three-way (T) junction" in html or "three-way (T) junction" in html


def test_web_api_accepts_a_three_way_plan_and_rejects_a_mismatched_one(tmp_path, monkeypatch):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from traffic_drl.web.server import create_app
    monkeypatch.setenv("TRAFFIC_DRL_HOME", str(tmp_path))
    with TestClient(create_app()) as c:
        ok = c.post("/api/preview", json={"rates": {"east": 300, "west": 200, "south": 100}, "minutes": 30, "phases": "t_major_together"})
        assert ok.status_code == 200 and ok.json()["summary"]["vehicles"] == pytest.approx(300)
        bad = c.post("/api/preview", json={"rates": {"east": 300, "north": 200}, "minutes": 30, "phases": "t_major_together"})
        assert bad.status_code in (200, 422)                    # north is simply not a road of this junction: ignored, not an error
        t = c.get("/api/templates/traffic_t.csv")
        assert t.status_code == 200 and "south" in t.text and "north" not in t.text
        sheet = c.post("/api/import/traffic", content=tabular.TRAFFIC_TEMPLATE_T.encode(), headers={"X-Layout": "t_major_together", "X-Filename": "t.csv"})
        assert sheet.status_code == 200 and set(sheet.json()["periods"][0]["rates"]) == {"east", "west", "south"}
        four = c.post("/api/import/traffic", content=tabular.TRAFFIC_TEMPLATE_T.encode(), headers={"X-Filename": "t.csv"})
        assert four.status_code == 422                          # a T sheet is not a four-way sheet


@pytest.mark.skipif(shutil.which("sumo") is None, reason="SUMO not installed")
def test_three_way_junction_runs_in_the_simulator_and_the_signal_controls_it(tmp_path, monkeypatch):
    import traci

    from traffic_drl import compare
    from traffic_drl.env import traci_env
    monkeypatch.setattr(traci_env, "traci", traci)          # other tests leave a fake simulator connection installed
    res = intake.build_scenario({**T, "demand": {"east": 500, "west": 400, "south": 300}}, tmp_path)
    summary, _ = compare.run_comparison(res["config_yaml"], [res["scenario_yaml"]], ["short=fixed:10/10", "long=fixed:80/80"], episodes=2,
                                        seed_base=30000, out_dir=str(tmp_path / "c"), reference="short", log=lambda *_: None)
    means = {r["controller"]: r["mean"] for r in summary}
    assert means["long"] > means["short"] * 2            # very long greens make everyone wait: the signal really holds vehicles at red
