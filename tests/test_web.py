"""The web API: validation, scenario building, agents, live comparison (fake simulator), evaluation errors, training jobs."""
import json
import os
import sys
import time

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from traffic_drl import demo_core as core  # noqa: E402
from traffic_drl import training_job as tj  # noqa: E402
from traffic_drl.web import server  # noqa: E402
from traffic_drl.web.server import create_app  # noqa: E402

HERE = os.path.dirname(__file__)
FAKE_RUN = os.path.join(HERE, "fake_run.py")
TRAFFIC = {"rates": {"east": 300, "north": 600, "west": 300, "south": 600}, "minutes": 30,
           "mix_pct": {"motorcycle": 62, "car": 22, "bus": 8, "goods": 8}, "turns_pct": {"left": 10, "right": 10}}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TRAFFIC_DRL_HOME", str(tmp_path))
    with TestClient(create_app()) as c:
        yield c


def test_index_and_static_files_are_served(client):
    page = client.get("/")
    assert page.status_code == 200 and "Signal Studio" in page.text
    assert client.get("/static/app.js").status_code == 200 and client.get("/static/app.css").status_code == 200


def test_preview_reports_load_and_rejects_bad_traffic(client):
    ok = client.post("/api/preview", json=TRAFFIC).json()
    assert ok["summary"]["vehicles"] == pytest.approx(900) and ok["advisories"] == []
    over = client.post("/api/preview", json={**TRAFFIC, "rates": {"east": 1500, "north": 1500, "west": 1500, "south": 1500}}).json()
    assert over["summary"]["peak_load"] > 1 and over["advisories"]
    bad = client.post("/api/preview", json={**TRAFFIC, "rates": {"east": 99999}})
    assert bad.status_code == 422 and "outside" in bad.json()["error"]


def test_scenario_is_built_and_saved(client, tmp_path):
    made = client.post("/api/scenario", json=TRAFFIC).json()
    d = tmp_path / "web" / "scenarios" / made["id"]
    assert (d / "my_junction.yaml").exists() and (d / "spec.yaml").exists() and made["summary"]["minutes"] == 30


def test_ids_are_validated_and_unknown_things_404(client):
    assert client.get("/api/compare/..%2Fetc").status_code in (400, 404)
    assert client.get("/api/compare/nope").status_code == 404
    assert client.get("/api/evaluate/nope").status_code == 404
    assert client.get("/api/train/nope").status_code == 404
    assert client.post("/api/compare", json={"scenario_id": "nope"}).status_code == 404
    assert client.post("/api/evaluate", json={"scenario_id": "bad id!"}).status_code == 400


def test_agents_listed_without_paths(client):
    agents = client.get("/api/agents").json()["agents"]
    assert any(a["id"] == "generalist" for a in agents) and all("path" not in a for a in agents)


def test_live_comparison_streams_events_from_the_three_controllers(client, monkeypatch):
    def fake_command(controller, scenario_yaml, checkpoint, seed, delay, out_path, **_):
        return [sys.executable, FAKE_RUN, "--out", out_path, "--controller", controller]

    monkeypatch.setattr(core, "build_run_command", fake_command)
    sid = client.post("/api/scenario", json=TRAFFIC).json()["id"]
    run = client.post("/api/compare", json={"scenario_id": sid, "agent_id": "generalist", "speed": "fast"}).json()
    counts, seen, last = {"fixed": 0, "rule": 0, "dqn": 0}, {"fixed": [], "rule": [], "dqn": []}, None
    for _ in range(100):
        last = client.get(f"/api/compare/{run['id']}", params=counts).json()
        for k in counts:
            seen[k] += last["events"][k]
            counts[k] = last["counts"][k]
        if last["done"] or last["failed"]:
            break
        time.sleep(0.1)
    assert last["done"] and not last["failed"]
    assert all(seen[k][0]["event"] == "start" and seen[k][-1]["event"] == "done" for k in seen)
    assert all(len(seen[k]) == counts[k] for k in seen)            # incremental polling returned every event exactly once


def test_comparison_failure_is_reported_not_hidden(client, monkeypatch):
    monkeypatch.setattr(core, "build_run_command", lambda c, s, k, seed, d, out, **_: [sys.executable, FAKE_RUN, "--out", out, "--controller", c, "--fail"])
    sid = client.post("/api/scenario", json=TRAFFIC).json()["id"]
    run = client.post("/api/compare", json={"scenario_id": sid}).json()
    for _ in range(100):
        r = client.get(f"/api/compare/{run['id']}").json()
        if r["failed"]:
            break
        time.sleep(0.1)
    assert r["failed"] and not r["done"]


def test_training_job_status_result_and_cancel(client, tmp_path):
    job = tmp_path / "jobs" / "my_junction_20260101_000000"
    job.mkdir(parents=True)
    tj.Status(str(job), state="running", episodes=10, seeds=[0], episode=4).update()
    r = client.get(f"/api/train/{job.name}").json()
    assert r["status"]["state"] == "running" and "result" not in r
    assert client.post(f"/api/train/{job.name}/cancel").json()["ok"] and (job / "cancel").exists()
    tj.Status(str(job), state="done", episodes=10, seeds=[0]).update()
    (job / "model.npz").write_bytes(b"x")
    (job / "result.json").write_text(json.dumps({"model": str(job / "model.npz"), "chosen_seed": 0}))
    done = client.get(f"/api/train/{job.name}").json()
    assert done["agent_id"] == f"job:{job.name}" and done["result"]["chosen_seed"] == 0
    # a finished job's agent is offered in the agent list
    assert any(a["id"] == f"job:{job.name}" for a in client.get("/api/agents").json()["agents"])


ONE_ROAD = {**TRAFFIC, "rates": {"east": 150, "north": 300, "west": 150, "south": 300}, "phases": "one_road_at_a_time",
            "current_green": {"east": 40, "north": 40, "west": 40, "south": 40}}


def test_one_road_scenario_reports_layout_and_the_cycle(client):
    r = client.post("/api/scenario", json=ONE_ROAD).json()
    assert r["layout"] == "one_road_at_a_time"
    assert r["baseline"]["green_seconds"] == [40, 40, 40, 40]
    assert r["baseline"]["cycle_seconds"] == 172 and r["baseline"]["red_seconds"][0] == 129


def test_bad_layout_is_a_422(client):
    assert client.post("/api/scenario", json={**ONE_ROAD, "phases": "roundabout"}).status_code == 422


def test_one_road_comparison_has_no_agent_and_passes_the_junction_config_and_plan(client, monkeypatch):
    seen = {}

    def fake_command(controller, scenario_yaml, checkpoint, seed, delay, out_path, config=None, green=None):
        seen[controller] = (config, green)
        return [sys.executable, FAKE_RUN, "--out", out_path, "--controller", controller]

    monkeypatch.setattr(core, "build_run_command", fake_command)
    sid = client.post("/api/scenario", json=ONE_ROAD).json()["id"]
    run = client.post("/api/compare", json={"scenario_id": sid, "speed": "fast"}).json()
    assert set(seen) == {"fixed", "rule"}                                   # no learned agent for this layout yet
    assert seen["fixed"][0].endswith(".junction.yaml") and seen["fixed"][1] == "40/40/40/40"
    for _ in range(100):
        last = client.get(f"/api/compare/{run['id']}").json()
        if last["done"] or last["failed"]:
            break
        time.sleep(0.1)
    assert last["done"] and set(last["events"]) == {"fixed", "rule"}


def test_training_is_refused_for_the_one_road_layout(client):
    sid = client.post("/api/scenario", json=ONE_ROAD).json()["id"]
    assert client.post("/api/train", json={"scenario_id": sid}).status_code == 400


def test_day_plan_rejects_a_bad_day(client):
    r = client.post("/api/day", json={"periods": [{"label": "Only", "rates": {"east": 100}}], "phases": "one_road_at_a_time"})
    assert r.status_code == 422 and "between 2 and" in r.json()["error"]


def test_day_plan_starts_a_job_and_reports_progress(client, monkeypatch):
    import json as _json
    started = {}

    class FakeProc:
        def poll(self):
            return 0

    def fake_popen(cmd, **_):
        started["cmd"] = cmd
        out = __import__("pathlib").Path(cmd[cmd.index("--out-dir") + 1])
        out.mkdir(parents=True, exist_ok=True)
        (out / "day_advice.json").write_text(_json.dumps({"headline": "ok", "periods": []}))
        (out / "report.html").write_text("<html></html>")
        return FakeProc()

    monkeypatch.setattr(server.subprocess, "Popen", fake_popen)
    periods = [{"label": "Night", "hours": "22:00-06:00", "rates": {"east": 40, "north": 60, "west": 40, "south": 60}},
               {"label": "Peak", "rates": {"east": 200, "north": 400, "west": 200, "south": 400}}]
    r = client.post("/api/day", json={"periods": periods, "phases": "one_road_at_a_time", "current_green": {"east": 40, "north": 40, "west": 40, "south": 40}})
    assert r.status_code == 200
    assert "advise-day" in started["cmd"] and started["cmd"][started["cmd"].index("--episodes") + 1] == "30"
    polled = client.get("/api/day/" + r.json()["id"]).json()
    assert polled["state"] == "done" and polled["advice"]["headline"] == "ok"
    assert client.get(polled["report_url"]).status_code == 200
    assert client.get("/api/day/nope-not-there").status_code == 404


def _fake_day_run(monkeypatch):
    import json as _json
    import pathlib

    started = {}

    class FakeProc:
        def poll(self):
            return 0

    def fake_popen(cmd, **_):
        started["cmd"] = cmd
        out = pathlib.Path(cmd[cmd.index("--out-dir") + 1])
        out.mkdir(parents=True, exist_ok=True)
        title = cmd[cmd.index("--title") + 1]
        (out / "day_advice.json").write_text(_json.dumps({"headline": "ok", "layout": "one_road_at_a_time", "min_green": 15.0,
                                                          "confidence": "preliminary", "periods": [{}, {}], "rule": {"min": 5},
                                                          "meta": {"title": title, "prepared_by": cmd[cmd.index("--prepared-by") + 1],
                                                                   "created": "2026-12-06"}}))
        return FakeProc()

    monkeypatch.setattr(server.subprocess, "Popen", fake_popen)
    return started


PERIODS = [{"label": "Night", "hours": "22:00-06:00", "rates": {"east": 40, "north": 60, "west": 40, "south": 60}},
           {"label": "Peak", "rates": {"east": 200, "north": 400, "west": 200, "south": 400}}]


def test_day_plan_carries_the_junction_name_and_is_listed_and_survives_a_restart(client, monkeypatch):
    started = _fake_day_run(monkeypatch)
    r = client.post("/api/day", json={"periods": PERIODS, "phases": "one_road_at_a_time", "junction_name": "Ratna Park junction",
                                      "prepared_by": "Traffic office", "current_green": {"east": 40, "north": 40, "west": 40, "south": 40}})
    assert r.status_code == 200 and started["cmd"][started["cmd"].index("--title") + 1] == "Ratna Park junction"
    plans = client.get("/api/days").json()["plans"]
    assert [p["title"] for p in plans] == ["Ratna Park junction"] and plans[0]["parts"] == 2 and plans[0]["created"] == "2026-12-06"
    with TestClient(create_app()) as restarted:                       # a new server process: it has no memory of the run
        again = restarted.get("/api/day/" + r.json()["id"])
        assert again.status_code == 200 and again.json()["state"] == "done"
        assert again.json()["advice"]["rule"]["min"] == 15.0         # the rule as it was simulated, not the default 5 s
        assert restarted.get("/api/day/0123456789").status_code == 404


def test_day_plan_rejects_impossible_hours_and_out_of_range_traffic(client, monkeypatch):
    _fake_day_run(monkeypatch)
    body = {"phases": "one_road_at_a_time", "current_green": {"east": 40, "north": 40, "west": 40, "south": 40}}
    bad_hours = [{**PERIODS[0], "hours": "25:00-26:00"}, PERIODS[1]]
    r = client.post("/api/day", json={**body, "periods": bad_hours})
    assert r.status_code == 422 and "not usable" in r.json()["error"]
    too_many = [{**PERIODS[0], "rates": {"east": 999999, "north": 60, "west": 40, "south": 60}}, PERIODS[1]]
    r = client.post("/api/day", json={**body, "periods": too_many})
    assert r.status_code == 422 and "outside" in r.json()["error"]


def test_saved_plan_list_is_empty_at_first(client):
    assert client.get("/api/days").json() == {"plans": []}


def test_spreadsheet_import_endpoints_and_templates(client):
    csv_text = b"part of the day,hours,east,north,west,south\nNight,22:00-06:00,40,60,40,60\nPeak,07:00-10:00,200,400,200,400\n"
    r = client.post("/api/import/traffic", content=csv_text, headers={"x-filename": "traffic.csv"})
    assert r.status_code == 200 and [p["label"] for p in r.json()["periods"]] == ["Night", "Peak"]
    bad = client.post("/api/import/traffic", content=b"part,east,north,west,south\nA,1,x,3,4\n")
    assert bad.status_code == 422 and "line 2, north" in bad.json()["error"]
    assert client.post("/api/import/traffic", content=b"PK\x03\x04junk", headers={"x-filename": "a.xlsx"}).status_code == 422
    counts = client.post("/api/import/counts", content=b"part of the day,before,after\nPeak,14,6\nPeak,11,8\n").json()
    assert counts["parts"]["Peak"]["before"] == [14, 11]
    assert client.get("/api/templates/traffic.csv").text.startswith("part of the day,hours,east")
    assert client.get("/api/templates/counts.csv").status_code == 200 and client.get("/api/templates/x.csv").status_code == 404
