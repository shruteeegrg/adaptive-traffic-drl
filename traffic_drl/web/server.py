"""Web API for the client application (FastAPI). Every heavy job runs in its own process, so the server stays responsive:

  POST /api/preview            validate traffic as the client edits it (no files), returns load + advisories
  POST /api/scenario           build the scenario files for the traffic, returns a scenario id
  GET  /api/agents             trained agents the client can play with (generalist, specialists, their own)
  POST /api/compare            start the three controllers live on a scenario;   GET /api/compare/{id}?since=..  poll events
  POST /api/evaluate           statistical evaluation + recommendation + report;  GET /api/evaluate/{id}  poll / result
  GET  /api/evaluate/{id}/report.html
  POST /api/day                recommend a timing for each period of the day;     GET /api/day/{id}  poll / result
  GET  /api/day/{id}/report.html
  POST /api/day/{id}/impact    after applying a plan: compare counted before/after changes with the predicted ones
  POST /api/train              start a training job;  GET /api/train/{id};  POST /api/train/{id}/cancel

The front end (static/) talks only to this API. Bound to localhost by default: this is a single-user local tool,
not a multi-tenant service (no accounts, no isolation between users).
"""

import datetime
import html
import json
import os
import re
import subprocess
import sys
import threading
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

import yaml
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from traffic_drl import auth as authmod
from traffic_drl import demo_core as core
from traffic_drl import intake, layouts
from traffic_drl import training_job as tj

STATIC = Path(__file__).with_name("static")
ID = re.compile(r"^[A-Za-z0-9_\-]{1,80}$")
SPEEDS = {"slow": 0.12, "normal": 0.05, "fast": 0.01}


class Traffic(BaseModel):
    rates: dict = Field(default_factory=dict)          # {"east": veh/h, "north": ..., "west": ..., "south": ...}
    minutes: float = 30
    swap: bool = False
    mix_pct: dict = Field(default_factory=dict)         # {"motorcycle": %, "car": %, "bus": %, "goods": %}
    turns_pct: dict = Field(default_factory=dict)       # {"left": %, "right": %}
    phases: str = "pairs"                               # how the signal runs: "pairs" | "one_road_at_a_time"
    current_green: dict = Field(default_factory=dict)   # the junction's present green seconds per road


class CompareIn(BaseModel):
    scenario_id: str
    agent_id: str = "generalist"
    seed: int = 40000
    speed: str = "normal"


class EvaluateIn(BaseModel):
    scenario_id: str
    agent_id: str = "generalist"
    episodes: int = 30


class DayPeriod(BaseModel):
    label: str = ""
    hours: str = ""
    rates: dict = Field(default_factory=dict)


class DayIn(BaseModel):
    periods: list[DayPeriod]
    phases: str = "pairs"
    current_green: dict = Field(default_factory=dict)
    mix_pct: dict = Field(default_factory=dict)
    turns_pct: dict = Field(default_factory=dict)
    episodes: int = 30
    junction_name: str = ""          # shown on the report and in the list of saved plans (optional)
    prepared_by: str = ""


class ImpactPeriod(BaseModel):
    label: str
    applied: str = "without_detectors"
    before: str = ""                 # counts typed as text: "12, 9, 15 ..."
    after: str = ""
    total_vehicles_per_hour_after: float = 0      # optional: all four roads together, to check the traffic was like the plan's


class ImpactIn(BaseModel):
    periods: list[ImpactPeriod]


class TrainIn(BaseModel):
    scenario_id: str
    episodes: int = tj.DEFAULT_EPISODES
    seeds: int = len(tj.DEFAULT_SEEDS)


def _safe(identifier: str) -> str:
    if not ID.match(identifier or ""):
        raise HTTPException(400, "bad id")
    return identifier


def _roads(layout: str) -> tuple:
    """The roads of the junction a layout is for (the four-way roads when the layout is unknown: intake then reports it)."""
    return layouts.approaches_of(layout) if layout in layouts.LAYOUTS else intake.APPROACHES


def _spec(t: Traffic, name: str = "my_junction") -> dict:
    roads = _roads(t.phases)
    rates = {a: float(t.rates.get(a, 0) or 0) for a in roads}
    return core.custom_spec(name, rates, t.minutes, t.swap, t.mix_pct, t.turns_pct, t.phases,
                            {a: t.current_green[a] for a in roads if a in t.current_green} or None)


def create_app() -> FastAPI:
    runs = {}        # compare id -> {"files": {key: (jsonl, err)}, "procs": {key: Popen}}

    @asynccontextmanager
    async def lifespan(_app):
        yield
        for run in runs.values():       # do not leave simulations running after the server stops
            stop(run)

    app = FastAPI(title="Signal Studio", docs_url=None, redoc_url=None, lifespan=lifespan)
    lock = threading.Lock()
    auth = authmod.Auth(tj.workspace() / "auth")
    if os.environ.get("TRAFFIC_DRL_AUTH", "").lower() == "required" and not auth.enabled():
        raise RuntimeError("TRAFFIC_DRL_AUTH=required but there are no accounts yet. Create the first admin with: traffic-drl users add NAME --role admin")

    # ------------------------------------------------------------- who may do what
    COOKIE, CSRF_HEADER = "ss_session", "signal-studio"
    LOOPBACK = ("127.0.0.1", "::1", "localhost", "testclient")

    def needed_role(method: str, path: str):
        """The lowest role that may make this request (None: anyone)."""
        if not path.startswith("/api/") or path.startswith("/api/auth/"):
            return None
        if path.startswith("/api/admin/"):
            return "admin"
        if path.endswith("/approve") or path.endswith("/withdraw"):
            return "admin"
        return "user"

    def current_user(request: Request):
        return auth.user_for(request.cookies.get(COOKIE, "")) if auth.enabled() else None

    def deny(code: int, message: str, **extra):
        return JSONResponse({"error": message, **extra}, status_code=code)

    @app.middleware("http")
    async def guard(request: Request, call_next):
        path, method = request.url.path, request.method
        need = needed_role(method, path)
        if auth.enabled() and (need is not None or path.startswith("/api/auth/")):
            user = current_user(request)
            if need is not None:
                if user is None:
                    return deny(401, "Sign in first.", signin=True)
                if user["must_change"]:
                    return deny(403, "Choose a new password before you continue.", must_change=True)
                if not authmod.allowed(user["role"], need):
                    auth.log(user["username"], "refused", f"{method} {path}", role=user["role"])
                    return deny(403, f"Your role ({user['role']}) may not do this. It needs {need} or higher.")
            if method not in ("GET", "HEAD", "OPTIONS") and path.startswith("/api/") and request.cookies.get(COOKIE) \
                    and request.headers.get("x-requested-with") != CSRF_HEADER:
                return deny(403, "This request did not come from the Signal Studio page.")
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        if path.startswith("/api/"):
            response.headers.setdefault("Cache-Control", "no-store")
        return response

    def who(request: Request) -> str:
        u = current_user(request)
        return u["username"] if u else "open"

    class LoginIn(BaseModel):
        username: str = Field(max_length=60)
        password: str = Field(max_length=200)

    class NewUserIn(LoginIn):
        role: str = "user"
        name: str = Field(default="", max_length=60)

    class PasswordIn(BaseModel):
        old: str = Field(max_length=200)
        new: str = Field(max_length=200)

    class ResetIn(BaseModel):
        password: str = Field(max_length=200)

    class RoleIn(BaseModel):
        role: str

    class DisabledIn(BaseModel):
        disabled: bool

    class NoteIn(BaseModel):
        note: str = Field(default="", max_length=300)

    def start_session(request: Request, username: str, password: str, ip: str):
        try:
            token, user = auth.login(username, password, ip=ip)
        except authmod.AuthError as e:
            return deny(401, str(e))
        res = JSONResponse({"user": user})
        res.set_cookie(COOKIE, token, max_age=authmod.SESSION_MAX_SECONDS, httponly=True, samesite="strict",
                       secure=request.url.scheme == "https", path="/")
        return res

    @app.get("/api/auth/me")
    def auth_me(request: Request):
        return {"enabled": auth.enabled(), "user": current_user(request), "roles": authmod.ROLE_TEXT}

    @app.post("/api/auth/login")
    def auth_login(body: LoginIn, request: Request):
        return start_session(request, body.username, body.password, request.client.host if request.client else "")

    @app.post("/api/auth/logout")
    def auth_logout(request: Request):
        auth.logout(request.cookies.get(COOKIE, ""))
        res = JSONResponse({"ok": True})
        res.delete_cookie(COOKIE, path="/")
        return res

    @app.post("/api/auth/signup")
    def auth_signup(body: NewUserIn, request: Request):
        """Anyone may create an account. It is always a plain user; only an admin can make another admin."""
        ip = request.client.host if request.client else ""
        if not auth.enabled():
            return deny(409, "Sign-in is not turned on yet, so there is nothing to sign up to.")
        try:
            auth.sign_up(body.username, body.password, body.name, ip)
        except authmod.AuthError as e:
            return deny(422, str(e))
        return start_session(request, body.username, body.password, ip)

    @app.post("/api/auth/setup")
    def auth_setup(body: NewUserIn, request: Request):
        """Turn sign-in on by creating the first account (an admin). Only while there are no accounts, and only from this computer."""
        ip = request.client.host if request.client else ""
        if auth.enabled():
            return deny(409, "Sign-in is already on.")
        if ip not in LOOPBACK:
            return deny(403, "The first account can only be created on the computer that runs Signal Studio.")
        try:
            auth.add_user(body.username, body.password, "admin", body.name, must_change=False, by="setup")
        except authmod.AuthError as e:
            return deny(422, str(e))
        return start_session(request, body.username, body.password, ip)

    @app.post("/api/auth/password")
    def auth_password(body: PasswordIn, request: Request):
        user = current_user(request)
        if user is None:
            return deny(401, "Sign in first.", signin=True)
        try:
            auth.change_password(user["username"], body.old, body.new)
        except authmod.AuthError as e:
            return deny(422, str(e))
        return {"ok": True}

    def admin_call(fn, *args):
        try:
            return fn(*args)
        except authmod.AuthError as e:
            return deny(422, str(e))

    @app.get("/api/admin/users")
    def admin_users():
        return {"users": auth.list_users(), "roles": authmod.ROLE_TEXT}

    @app.post("/api/admin/users")
    def admin_add(body: NewUserIn, request: Request):
        r = admin_call(auth.add_user, body.username, body.password, body.role, body.name, True, who(request))
        return r if isinstance(r, Response) else {"user": r}

    @app.post("/api/admin/users/{name}/role")
    def admin_role(name: str, body: RoleIn, request: Request):
        r = admin_call(auth.set_role, name, body.role, who(request))
        return r if isinstance(r, Response) else {"user": r}

    @app.post("/api/admin/users/{name}/disabled")
    def admin_disabled(name: str, body: DisabledIn, request: Request):
        r = admin_call(auth.set_disabled, name, body.disabled, who(request))
        return r if isinstance(r, Response) else {"user": r}

    @app.post("/api/admin/users/{name}/password")
    def admin_reset(name: str, body: ResetIn, request: Request):
        r = admin_call(auth.reset_password, name, body.password, who(request))
        return r if isinstance(r, Response) else {"user": r}

    @app.get("/api/admin/activity")
    def admin_activity():
        return {"activity": auth.activity(300)}

    def approval_file(did: str) -> Path:
        return tj.workspace() / "web" / "days" / _safe(did) / "approval.json"

    def read_approval(did: str):
        try:
            return json.loads(approval_file(did).read_text())
        except (OSError, ValueError):
            return None

    evals = {}       # evaluate id -> {"dir": Path, "proc": Popen, "episodes": int}

    def web_dir(*parts) -> Path:
        d = tj.workspace().joinpath("web", *parts)
        d.mkdir(parents=True, exist_ok=True)
        return d

    # ------------------------------------------------------------------ traffic
    @app.post("/api/preview")
    def preview(t: Traffic):
        try:
            return intake.preview(_spec(t))
        except intake.SpecError as e:
            return JSONResponse({"error": str(e)}, status_code=422)

    @app.post("/api/scenario")
    def scenario(t: Traffic):
        sid = uuid.uuid4().hex[:10]
        d = web_dir("scenarios", sid)
        spec = _spec(t)
        try:
            built = intake.build_scenario(spec, str(d))
        except intake.SpecError as e:
            return JSONResponse({"error": str(e)}, status_code=422)
        (d / "spec.yaml").write_text(yaml.safe_dump(spec, sort_keys=False))
        (d / "context.json").write_text(json.dumps(built["context"]))
        junction = {"layout": built["layout"], "config_yaml": built["config_yaml"], "fixed_plan": built["fixed_plan"],
                    "fixed_plan_given": built["fixed_plan_given"]}
        (d / "junction.json").write_text(json.dumps(junction))
        return {"id": sid, "summary": built["summary"], "advisories": built["advisories"], "layout": built["layout"],
                "baseline": {"green_seconds": built["fixed_plan"], **layouts.cycle_summary(built["fixed_plan"])}}

    def junction_of(d: Path) -> dict:
        p = d / "junction.json"
        return json.loads(p.read_text()) if p.exists() else {"layout": "pairs", "config_yaml": None, "fixed_plan": None}

    def scenario_dir(sid: str) -> Path:
        d = tj.workspace() / "web" / "scenarios" / _safe(sid)
        if not (d / "spec.yaml").exists():
            raise HTTPException(404, "unknown scenario")
        return d

    # ------------------------------------------------------------------- agents
    # Plain names for the shipped agents (their file names mean nothing to a visitor)
    AGENT_NAMES = {
        "gen": ("Early all-round agent", "An earlier all-round agent, trained on cars only."),
        "dqfd_rush": ("Rush-hour agent", "Trained on heavy morning rush-hour traffic."),
        "dqfd_tidal": ("Tidal-flow agent", "Trained on traffic where the busy roads swap halfway."),
        "dqk_rush": ("Kathmandu rush-hour agent", "Trained on rush-hour traffic with a Kathmandu vehicle mix."),
        "dqk_tidal": ("Kathmandu tidal-flow agent", "Trained on tidal traffic with a Kathmandu vehicle mix."),
        "dqk_peak": ("Kathmandu peak agent", "Trained on near-capacity traffic with a Kathmandu vehicle mix."),
        "dqh_r2": ("Uneven roads agent (2 to 1)", "Trained on traffic where the busy roads carry twice the others."),
        "dqh_r4": ("Uneven roads agent (4 to 1)", "Trained on traffic where the busy roads carry four times the others."),
        "dqh_r8": ("Uneven roads agent (8 to 1)", "Trained on traffic where the busy roads carry eight times the others."),
    }

    def agents() -> list:
        out = []
        if (core.ROOT / core.GENERALIST).exists():
            out.append({"id": "generalist", "label": "All-round agent",
                        "note": "Trained on 30 different traffic patterns (mixed vehicles, turning, quiet to near capacity). It has not seen this exact traffic.",
                        "path": core.GENERALIST})
        jobs = tj.workspace() / "jobs"
        if jobs.exists():
            for r in sorted(jobs.glob("*/result.json"), reverse=True):
                out.insert(0, {"id": f"job:{r.parent.name}", "label": f"Trained here ({r.parent.name})",
                               "note": "Trained here, on the traffic you built. Not tested until you check whether the difference is real.",
                               "path": str(r.parent / "model.npz")})
        try:
            manifest = json.loads((core.ROOT / "models" / "manifest.json").read_text())["models"]
        except (OSError, ValueError, KeyError):
            manifest = {}
        for key, m in manifest.items():
            if key == "gen2":                      # this is the generalist above
                continue
            if (core.ROOT / m["default"]).exists():
                name, note = AGENT_NAMES.get(key, (key.replace("_", " ").capitalize() + " agent", f"Trained for {m['scenario']}."))
                out.append({"id": f"model:{key}", "label": name, "note": note, "path": m["default"]})
        return out

    def agent_path(agent_id: str) -> str:
        for a in agents():
            if a["id"] == agent_id:
                return a["path"]
        raise HTTPException(404, "unknown agent")

    @app.get("/api/agents")
    def agent_list():
        return {"agents": [{k: v for k, v in a.items() if k != "path"} for a in agents()]}

    # ------------------------------------------------------------------ compare
    def stop(run):
        for p in run["procs"].values():
            if p.poll() is None:
                p.terminate()

    @app.post("/api/compare")
    def compare_start(c: CompareIn):
        d = scenario_dir(c.scenario_id)
        junction = junction_of(d)
        pairs = junction["layout"] == "pairs"
        checkpoint = agent_path(c.agent_id) if pairs else ""      # no learned agent yet for the other layouts
        plan = "/".join(f"{g:g}" for g in junction["fixed_plan"]) if junction.get("fixed_plan") else None
        rid = uuid.uuid4().hex[:10]
        out = web_dir("compare", rid)
        files, procs = {}, {}
        with lock:
            for old in runs.values():
                stop(old)
            for key in (core.KEYS if pairs else [k for k in core.KEYS if k != "dqn"]):
                files[key] = (str(out / f"{key}.jsonl"), str(out / f"{key}.err"))
                cmd = core.build_run_command(key, str(d / "my_junction.yaml"), checkpoint, c.seed,
                                             SPEEDS.get(c.speed, SPEEDS["normal"]), files[key][0],
                                             config=junction["config_yaml"], green=plan)
                procs[key] = core.launch(cmd, files[key][1])
            runs[rid] = {"files": files, "procs": procs}
        return {"id": rid}

    @app.get("/api/compare/{rid}")
    def compare_poll(rid: str, fixed: int = 0, rule: int = 0, dqn: int = 0):
        run = runs.get(_safe(rid))
        if not run:
            raise HTTPException(404, "unknown run")
        since = {"fixed": fixed, "rule": rule, "dqn": dqn}
        events, counts, done, failed = {}, {}, True, None
        for key in run["files"]:
            path, err = run["files"][key]
            all_events, _ = core.read_new_events(path, 0)
            events[key], counts[key] = all_events[since[key]:], len(all_events)
            finished = any(e.get("event") == "done" for e in all_events)
            done = done and finished
            code = run["procs"][key].poll()
            if code not in (None, 0) and not finished and not failed:
                failed = core.tail(err) or "the simulation could not start"
        return {"events": events, "counts": counts, "done": done, "failed": failed}

    # ----------------------------------------------------------------- evaluate
    @app.post("/api/evaluate")
    def evaluate_start(e: EvaluateIn):
        d = scenario_dir(e.scenario_id)
        pairs = junction_of(d)["layout"] == "pairs"
        checkpoint = agent_path(e.agent_id) if pairs else None
        episodes = min(max(int(e.episodes), 5), 200)
        eid = uuid.uuid4().hex[:10]
        out = web_dir("evals", eid)
        cmd = [sys.executable, "-m", "traffic_drl.cli", "advise", "--spec", str(d / "spec.yaml"),
               "--episodes", str(episodes), "--out-dir", str(out / "out")]
        if checkpoint:
            cmd += ["--dqn", f"dqn={checkpoint}@{core.ROOT / core.config_for(checkpoint)}"]
        proc = subprocess.Popen(cmd, cwd=str(core.ROOT), stdout=open(out / "job.log", "w"), stderr=subprocess.STDOUT)
        evals[eid] = {"dir": out, "proc": proc, "episodes": episodes, "total": 3 if checkpoint else 2}
        return {"id": eid}

    @app.get("/api/evaluate/{eid}")
    def evaluate_poll(eid: str):
        ev = evals.get(_safe(eid))
        if not ev:
            raise HTTPException(404, "unknown evaluation")
        log = (ev["dir"] / "job.log").read_text() if (ev["dir"] / "job.log").exists() else ""
        finished = log.count(" done (")
        code = ev["proc"].poll()
        advice_path = ev["dir"] / "out" / "advice.json"
        if code is None:
            return {"state": "running", "finished": finished, "total": ev["total"], "episodes": ev["episodes"]}
        if code == 0 and advice_path.exists():
            advice = json.loads(advice_path.read_text())
            advice.pop("table_markdown", None)
            return {"state": "done", "advice": advice, "report_url": f"/api/evaluate/{eid}/report.html"}
        return {"state": "failed", "message": "\n".join(log.strip().splitlines()[-6:])}

    @app.get("/api/evaluate/{eid}/report.html")
    def evaluate_report(eid: str):
        path = tj.workspace() / "web" / "evals" / _safe(eid) / "out" / "report.html"
        if not path.exists():
            raise HTTPException(404, "report not ready")
        return FileResponse(path, media_type="text/html",
                            headers={"Content-Disposition": 'inline; filename="signal_timing_report.html"'})

    # ---------------------------------------------------------------------- day
    days = {}        # day id -> {"dir": Path, "proc": Popen, "periods": int, "episodes": int}

    @app.post("/api/day")
    def day_start(d: DayIn, request: Request):
        t = Traffic(phases=d.phases, current_green=d.current_green, mix_pct=d.mix_pct, turns_pct=d.turns_pct)
        roads = _roads(d.phases)
        first = {a: float((d.periods[0].rates if d.periods else {}).get(a, 0) or 0) for a in roads}
        spec = _spec(t.model_copy(update={"rates": first}), "my_day")
        for key in ("demand", "duration_minutes"):
            spec.pop(key, None)
        spec["day"] = []
        for i, p in enumerate(d.periods, start=1):
            entry = {"label": p.label.strip() or f"Period {i}",
                     "demand": {a: float(p.rates.get(a, 0) or 0) for a in roads}}
            if p.hours.strip():
                entry["hours"] = p.hours.strip()
            spec["day"].append(entry)
        did = uuid.uuid4().hex[:10]
        out = web_dir("days", did)
        me = current_user(request)
        if me and not d.prepared_by.strip():
            d.prepared_by = me["name"]
        try:
            intake.build_day(spec, str(out / "check"))          # validate before starting the simulations
        except intake.SpecError as e:
            return JSONResponse({"error": str(e)}, status_code=422)
        (out / "spec.yaml").write_text(yaml.safe_dump(spec, sort_keys=False))
        episodes = min(max(int(d.episodes), 5), 200)
        cmd = [sys.executable, "-m", "traffic_drl.cli", "advise-day", "--spec", str(out / "spec.yaml"),
               "--episodes", str(episodes), "--out-dir", str(out / "out"),
               "--title", d.junction_name.strip()[:80], "--prepared-by", d.prepared_by.strip()[:80]]
        proc = subprocess.Popen(cmd, cwd=str(core.ROOT), stdout=open(out / "job.log", "w"), stderr=subprocess.STDOUT)
        days[did] = {"dir": out, "proc": proc, "periods": len(spec["day"]), "episodes": episodes}
        auth.log(who(request), "plan_started", did, title=d.junction_name.strip()[:80])
        return {"id": did}

    def with_effective_rule(advice: dict) -> dict:
        """Plans saved before the rule was recorded as simulated show the default minimum green; the run itself used the floor."""
        from traffic_drl import dayplan

        if advice.get("min_green") and advice.get("layout"):
            advice["rule"] = dayplan.effective_rule(advice["layout"], advice["min_green"])
        return advice

    def finished_day(did: str):
        """A day plan that finished (this run of the server or an earlier one): its advice, else None."""
        path = tj.workspace() / "web" / "days" / did / "out" / "day_advice.json"
        return with_effective_rule(json.loads(path.read_text())) if path.exists() else None

    # ------------------------------------------------------------------ spreadsheets
    async def read_upload(request: Request) -> list:
        from traffic_drl import tabular

        data = await request.body()
        try:
            return tabular.read_table(data, request.headers.get("x-filename", ""))
        except tabular.TableError as e:
            raise HTTPException(422, str(e))

    @app.post("/api/import/traffic")
    async def import_traffic(request: Request):
        """Traffic per part of the day from an uploaded or pasted sheet; the page fills its table from the answer."""
        from traffic_drl import tabular

        rows = await read_upload(request)
        try:
            layout = request.headers.get("x-layout", "pairs")
            return {"periods": tabular.parse_traffic(rows, max_rate=intake.MAX_RATE_PER_APPROACH, roads=_roads(layout))}
        except tabular.TableError as e:
            return JSONResponse({"error": str(e)}, status_code=422)

    @app.post("/api/import/counts")
    async def import_counts(request: Request):
        """Before/after counts per part of the day from an uploaded or pasted sheet."""
        from traffic_drl import tabular

        rows = await read_upload(request)
        try:
            return {"parts": tabular.parse_counts(rows)}
        except tabular.TableError as e:
            return JSONResponse({"error": str(e)}, status_code=422)

    @app.get("/api/templates/{name}")
    def template(name: str):
        from traffic_drl import tabular

        text = {"traffic.csv": tabular.TRAFFIC_TEMPLATE, "traffic_t.csv": tabular.TRAFFIC_TEMPLATE_T, "counts.csv": tabular.COUNTS_TEMPLATE}.get(name)
        if text is None:
            raise HTTPException(404, "no such template")
        return Response(text, media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="{name}"'})

    @app.get("/api/days")
    def day_list():
        """Saved day plans, newest first: enough to recognise each one and open it again."""
        found = []
        root = tj.workspace() / "web" / "days"
        for path in root.glob("*/out/day_advice.json") if root.exists() else []:
            try:
                a = json.loads(path.read_text())
            except (OSError, ValueError):
                continue
            meta = a.get("meta") or {}
            found.append({"id": path.parent.parent.name, "title": meta.get("title") or "Untitled junction",
                          "prepared_by": meta.get("prepared_by", ""), "created": meta.get("created") or datetime.date.fromtimestamp(path.stat().st_mtime).isoformat(),
                          "parts": len(a.get("periods", [])), "confidence": a.get("confidence", ""),
                          "headline": a.get("headline", ""), "approval": (read_approval(path.parent.parent.name) or {}).get("status", ""),
                          "_t": path.stat().st_mtime})
        found.sort(key=lambda x: x["_t"], reverse=True)
        return {"plans": [{k: v for k, v in f.items() if k != "_t"} for f in found[:20]]}

    @app.get("/api/day/{did}")
    def day_poll(did: str):
        day = days.get(_safe(did))
        if not day:
            advice = finished_day(did)               # the server was restarted since: the saved result is still there
            if advice is None:
                raise HTTPException(404, "unknown day plan")
            return {"state": "done", "advice": advice, "report_url": f"/api/day/{did}/report.html", "approval": read_approval(did)}
        out = day["dir"] / "out"
        log = (day["dir"] / "job.log").read_text() if (day["dir"] / "job.log").exists() else ""
        code = day["proc"].poll()
        if code is None:
            finished = len(list(out.glob("period*/evaluation/compare_summary.csv")))
            return {"state": "running", "finished": finished, "total": day["periods"], "episodes": day["episodes"]}
        if code == 0 and (out / "day_advice.json").exists():
            return {"state": "done", "advice": with_effective_rule(json.loads((out / "day_advice.json").read_text())),
                    "report_url": f"/api/day/{did}/report.html", "approval": read_approval(did)}
        return {"state": "failed", "message": "\n".join(log.strip().splitlines()[-6:])}

    @app.get("/api/day/{did}/report.html")
    def day_report(did: str):
        path = tj.workspace() / "web" / "days" / _safe(did) / "out" / "report.html"
        if not path.exists():
            raise HTTPException(404, "report not ready")
        page = path.read_text(encoding="utf-8")
        ap = read_approval(did)
        if ap:
            ok = ap["status"] == "approved"
            note = f" Note: {html.escape(ap['note'])}" if ap.get("note") else ""
            banner = (f'<p style="margin:0;padding:10px 16px;font:600 14px system-ui;color:#fff;background:{"#1e6b3a" if ok else "#8a4b00"}">'
                      f'{"Approved" if ok else "Approval withdrawn"} by {html.escape(ap["name"])} ({html.escape(ap["role"])}) on {html.escape(ap["at"])}.{note}</p>')
            page = page.replace("<body>", "<body>" + banner, 1) if "<body>" in page else banner + page
        return HTMLResponse(page, headers={"Content-Disposition": 'inline; filename="day_timing_report.html"'})

    def sign_off(did: str, request: Request, status: str, note: str):
        user = current_user(request)
        if user is None:
            return deny(409, "Approval needs sign-in to be turned on, so that the approval shows who gave it. Run: traffic-drl users add NAME --role admin")
        if finished_day(_safe(did)) is None:
            raise HTTPException(404, "that day plan is not finished")
        if status == "withdrawn" and (read_approval(did) or {}).get("status") != "approved":
            return deny(409, "This plan is not approved, so there is nothing to withdraw.")
        record = {"status": status, "by": user["username"], "name": user["name"], "role": user["role"],
                  "at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "note": note.strip()}
        approval_file(did).write_text(json.dumps(record, indent=2))
        auth.log(user["username"], "plan_" + ("approved" if status == "approved" else "approval_withdrawn"), did, note=note.strip())
        return {"approval": record}

    @app.post("/api/day/{did}/approve")
    def day_approve(did: str, body: NoteIn, request: Request):
        return sign_off(did, request, "approved", body.note)

    @app.post("/api/day/{did}/withdraw")
    def day_withdraw(did: str, body: NoteIn, request: Request):
        return sign_off(did, request, "withdrawn", body.note)

    @app.post("/api/day/{did}/impact")
    def day_impact(did: str, body: ImpactIn):
        from traffic_drl import impact, report

        out = tj.workspace() / "web" / "days" / _safe(did) / "out"
        if not (out / "day_advice.json").exists():
            raise HTTPException(404, "that day plan is not finished")
        advice = json.loads((out / "day_advice.json").read_text())
        try:
            entries = []
            for p in body.periods:
                if not p.before.strip() and not p.after.strip():
                    continue                                    # period left empty: not measured
                e = {"label": p.label, "applied": p.applied, "before": impact.parse_counts(p.before, f"{p.label} before"),
                     "after": impact.parse_counts(p.after, f"{p.label} after")}
                if p.total_vehicles_per_hour_after > 0:
                    e["total_vehicles_per_hour_after"] = p.total_vehicles_per_hour_after
                entries.append(e)
            result = impact.assess(advice, {"periods": entries})
        except impact.ImpactError as e:
            return JSONResponse({"error": str(e)}, status_code=422)
        report.write_impact_report(result, str(out / "impact_report.html"))
        result["texts"] = impact.OUTCOME_TEXT
        result["report_url"] = f"/api/day/{did}/impact_report.html"
        return result

    @app.get("/api/day/{did}/impact_report.html")
    def day_impact_report(did: str):
        path = tj.workspace() / "web" / "days" / _safe(did) / "out" / "impact_report.html"
        if not path.exists():
            raise HTTPException(404, "report not ready")
        return FileResponse(path, media_type="text/html",
                            headers={"Content-Disposition": 'inline; filename="impact_report.html"'})

    # -------------------------------------------------------------------- train
    @app.post("/api/train")
    def train_start(t: TrainIn):
        d = scenario_dir(t.scenario_id)
        if junction_of(d)["layout"] != "pairs":
            raise HTTPException(400, "Training your own agent is only available for the pairs layout so far.")
        episodes = min(max(int(t.episodes), 2), 300)
        job_dir, _ = tj.start_job(str(d / "my_junction.yaml"), name="my_junction", episodes=episodes,
                                  seeds=tuple(range(min(max(int(t.seeds), 1), 6))))
        return {"id": Path(job_dir).name, "estimate_minutes": tj.estimate_minutes(episodes, t.seeds)}

    @app.get("/api/train/{jid}")
    def train_poll(jid: str):
        d = tj.workspace() / "jobs" / _safe(jid)
        if not d.exists():
            raise HTTPException(404, "unknown job")
        status = tj.read_status(str(d))
        out = {"status": status}
        if status.get("state") == "done" and (d / "result.json").exists():
            out["result"] = json.loads((d / "result.json").read_text())
            out["agent_id"] = f"job:{jid}"
        return out

    @app.post("/api/train/{jid}/cancel")
    def train_cancel(jid: str):
        d = tj.workspace() / "jobs" / _safe(jid)
        if not d.exists():
            raise HTTPException(404, "unknown job")
        tj.request_cancel(str(d))
        return {"ok": True}

    # ------------------------------------------------------------------- static
    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-store"})

    app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")

    return app


def serve(host: str = "127.0.0.1", port: int = 8000, open_browser: bool = True) -> None:
    import uvicorn

    if open_browser:
        import webbrowser

        threading.Timer(1.2, lambda: webbrowser.open(f"http://{host}:{port}")).start()
    uvicorn.run(create_app(), host=host, port=port, log_level="warning")
