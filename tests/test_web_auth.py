"""Sign-in, roles, approval and the activity log through the web API."""
import json

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from traffic_drl.web.server import create_app  # noqa: E402

PW = "correct-horse-battery"
H = {"X-Requested-With": "signal-studio"}


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("TRAFFIC_DRL_HOME", str(tmp_path))
    return tmp_path


def make(home, role_names=("user", "admin")):
    """An app with one account per role (user name = role name)."""
    from traffic_drl.auth import Auth

    a = Auth(home / "auth")
    for r in role_names:
        a.add_user(r + "-user", PW, r, r.title(), must_change=False)
    return create_app()


def signed_in(app, name):
    c = TestClient(app)
    r = c.post("/api/auth/login", json={"username": name + "-user", "password": PW}, headers=H)
    assert r.status_code == 200, r.text
    return c


def finished_plan(home, did="plan000001"):
    out = home / "web" / "days" / did / "out"
    out.mkdir(parents=True)
    (out / "day_advice.json").write_text(json.dumps({"headline": "h", "periods": [], "meta": {"title": "Ratna Park"}}))
    (out / "report.html").write_text("<html><body><h1>Report</h1></body></html>")
    return did


def test_open_mode_changes_nothing(home):
    with TestClient(create_app()) as c:
        me = c.get("/api/auth/me").json()
        assert me["enabled"] is False and me["user"] is None
        assert c.get("/api/agents").status_code == 200
        assert c.post("/api/preview", json={"rates": {}, "minutes": 30}).status_code != 401


def test_everything_needs_sign_in_once_an_account_exists(home):
    c = TestClient(make(home))
    assert c.get("/api/agents").status_code == 401
    assert c.get("/api/days").status_code == 401
    assert c.get("/").status_code == 200 and c.get("/static/app.js").status_code == 200   # the page itself loads
    assert c.get("/api/auth/me").json()["enabled"] is True


def test_wrong_password_and_lockout(home):
    app = make(home)
    c = TestClient(app)
    for _ in range(5):
        assert c.post("/api/auth/login", json={"username": "admin-user", "password": "nope-nope-nope"}, headers=H).status_code == 401
    r = c.post("/api/auth/login", json={"username": "admin-user", "password": PW}, headers=H)
    assert r.status_code == 401 and "Too many" in r.json()["error"]


def test_roles_gate_requests(home):
    app = make(home)
    user, admin = signed_in(app, "user"), signed_in(app, "admin")
    did = finished_plan(home)
    assert user.get("/api/days").status_code == 200
    assert user.post("/api/preview", json={}, headers=H).status_code != 403
    assert user.post(f"/api/day/{did}/approve", json={}, headers=H).status_code == 403
    assert admin.post(f"/api/day/{did}/approve", json={}, headers=H).status_code == 200
    assert user.get("/api/admin/users").status_code == 403 and user.post("/api/admin/users/user-user/role", json={"role": "admin"}, headers=H).status_code == 403


def test_a_request_without_the_page_header_is_refused_when_signed_in(home):
    c = signed_in(make(home), "user")
    r = c.post("/api/preview", json={})
    assert r.status_code == 403 and "did not come" in r.json()["error"]


def test_cookie_is_http_only_and_strict_and_logout_ends_the_session(home):
    app = make(home)
    c = TestClient(app)
    r = c.post("/api/auth/login", json={"username": "user-user", "password": PW}, headers=H)
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie
    assert c.get("/api/days").status_code == 200
    c.post("/api/auth/logout", headers=H)
    assert c.get("/api/days").status_code == 401


def test_approval_is_recorded_shown_in_the_report_and_can_be_withdrawn(home):
    app = make(home)
    eng = signed_in(app, "admin")
    did = finished_plan(home)
    assert eng.post(f"/api/day/{did}/withdraw", json={}, headers=H).status_code == 409        # nothing to withdraw yet
    ok = eng.post(f"/api/day/{did}/approve", json={"note": "checked on site"}, headers=H).json()["approval"]
    assert ok["status"] == "approved" and ok["by"] == "admin-user" and ok["role"] == "admin"
    assert eng.get(f"/api/day/{did}").json()["approval"]["note"] == "checked on site"
    assert eng.get("/api/days").json()["plans"][0]["approval"] == "approved"
    page = eng.get(f"/api/day/{did}/report.html").text
    assert "Approved by Admin (admin)" in page and "checked on site" in page
    eng.post(f"/api/day/{did}/withdraw", json={}, headers=H)
    assert "Approval withdrawn by" in eng.get(f"/api/day/{did}/report.html").text


def test_approval_note_is_escaped_in_the_report(home):
    eng = signed_in(make(home), "admin")
    did = finished_plan(home)
    eng.post(f"/api/day/{did}/approve", json={"note": "<script>alert(1)</script>"}, headers=H)
    assert "<script>alert(1)" not in eng.get(f"/api/day/{did}/report.html").text


def test_approval_needs_sign_in_to_be_on(home):
    did = finished_plan(home)
    with TestClient(create_app()) as c:
        assert c.post(f"/api/day/{did}/approve", json={}).status_code == 409


def test_admin_manages_people_and_cannot_remove_the_last_admin(home):
    app = make(home)
    admin = signed_in(app, "admin")
    r = admin.post("/api/admin/users", json={"username": "new.person", "password": PW + "x", "role": "user", "name": "New Person"}, headers=H)
    assert r.status_code == 200 and r.json()["user"]["must_change"] is True
    assert admin.post("/api/admin/users", json={"username": "new.person", "password": PW + "x", "role": "user"}, headers=H).status_code == 422
    assert admin.post("/api/admin/users/admin-user/disabled", json={"disabled": True}, headers=H).status_code == 422
    assert admin.post("/api/admin/users/new.person/role", json={"role": "admin"}, headers=H).json()["user"]["role"] == "admin"
    actions = [a["action"] for a in admin.get("/api/admin/activity").json()["activity"]]
    assert "user_added" in actions and "role_changed" in actions and "login" in actions


def test_a_new_person_must_choose_their_own_password_first(home):
    app = make(home)
    admin = signed_in(app, "admin")
    admin.post("/api/admin/users", json={"username": "fresh.user", "password": PW + "x", "role": "user"}, headers=H)
    c = TestClient(app)
    assert c.post("/api/auth/login", json={"username": "fresh.user", "password": PW + "x"}, headers=H).status_code == 200
    blocked = c.get("/api/days")
    assert blocked.status_code == 403 and blocked.json()["must_change"] is True
    assert c.post("/api/auth/password", json={"old": PW + "x", "new": "a-much-better-phrase"}, headers=H).status_code == 200
    assert c.get("/api/days").status_code == 200


def test_disabling_an_account_ends_its_session(home):
    app = make(home)
    admin, viewer = signed_in(app, "admin"), signed_in(app, "user")
    assert viewer.get("/api/days").status_code == 200
    admin.post("/api/admin/users/user-user/disabled", json={"disabled": True}, headers=H)
    assert viewer.get("/api/days").status_code == 401


def test_first_account_setup_and_required_mode(home, monkeypatch):
    with TestClient(create_app()) as c:
        r = c.post("/api/auth/setup", json={"username": "first.admin", "password": PW, "name": "First"})
        assert r.status_code == 200 and r.json()["user"]["role"] == "admin"
        assert c.post("/api/auth/setup", json={"username": "second", "password": PW}, headers=H).status_code == 409
        assert c.get("/api/days", headers=H).status_code == 200
    monkeypatch.setenv("TRAFFIC_DRL_AUTH", "required")
    monkeypatch.setenv("TRAFFIC_DRL_HOME", str(home / "empty"))
    with pytest.raises(RuntimeError, match="no accounts"):
        create_app()


def test_security_headers(home):
    r = TestClient(create_app()).get("/")
    assert r.headers["x-content-type-options"] == "nosniff" and r.headers["referrer-policy"] == "no-referrer"


def test_anyone_can_sign_up_as_a_user_and_cannot_pick_the_role(home):
    app = make(home)
    c = TestClient(app)
    r = c.post("/api/auth/signup", json={"username": "visitor.one", "password": PW, "name": "Visitor One", "role": "admin"}, headers=H)
    assert r.status_code == 200 and r.json()["user"]["role"] == "user"
    assert c.get("/api/days").status_code == 200                              # signed in straight away
    assert c.get("/api/admin/users").status_code == 403                      # and cannot reach the admin pages
    assert c.post("/api/auth/signup", json={"username": "visitor.one", "password": PW}, headers=H).status_code == 422


def test_sign_up_is_refused_while_sign_in_is_off(home):
    with TestClient(create_app()) as c:
        assert c.post("/api/auth/signup", json={"username": "visitor.one", "password": PW}).status_code == 409
