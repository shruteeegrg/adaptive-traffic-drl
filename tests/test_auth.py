"""Accounts, roles, sessions, lockout and the activity log (no web server)."""
import json
import os
import stat

import pytest

from traffic_drl import auth


class Clock:
    def __init__(self):
        self.t = 1_800_000_000.0

    def __call__(self):
        return self.t


@pytest.fixture
def a(tmp_path):
    clock = Clock()
    x = auth.Auth(tmp_path / "auth", clock=clock)
    x.clock_ = clock
    return x


GOOD = "river-stone-lamp-47"


def test_no_accounts_means_open_mode_and_the_first_account_turns_sign_in_on(a):
    assert not a.enabled()
    a.add_user("sita.admin", GOOD, "admin", "Sita")
    assert a.enabled() and a.public("sita.admin")["role"] == "admin" and a.public("sita.admin")["must_change"]


def test_passwords_are_hashed_and_the_file_is_private(a):
    a.add_user("ram.analyst", GOOD, "analyst")
    raw = a.users_path.read_text()
    assert GOOD not in raw and "scrypt" not in raw and json.loads(raw)["ram.analyst"]["hash"]
    assert stat.S_IMODE(os.stat(a.users_path).st_mode) == 0o600


def test_weak_passwords_are_refused_and_ordinary_long_ones_are_not(a):
    with pytest.raises(auth.AuthError, match="at least 10"):
        a.add_user("ram.analyst", "short1", "analyst")
    with pytest.raises(auth.AuthError, match="too easy"):
        a.add_user("ramesh", "ramesh-2026-abc", "viewer")                # contains the user name
    with pytest.raises(auth.AuthError, match="too easy"):
        a.add_user("ram.x", "letmein123", "viewer")                      # on the common list
    with pytest.raises(auth.AuthError, match="repeats"):
        a.add_user("ram.y", "aaaaaaaaaaaaaa", "viewer")
    a.add_user("ram.z", "Password123", "viewer")                         # long enough, not common: allowed


@pytest.mark.parametrize("name", ["ab", "Has Space", "-lead", "x" * 41, "semi;colon"])
def test_bad_user_names_are_refused(a, name):
    with pytest.raises(auth.AuthError, match="user name"):
        a.add_user(name, GOOD, "viewer")


def test_duplicate_names_and_unknown_roles_are_refused(a):
    a.add_user("ram.analyst", GOOD, "analyst")
    with pytest.raises(auth.AuthError, match="taken"):
        a.add_user("RAM.analyst", GOOD, "viewer")
    with pytest.raises(auth.AuthError, match="role"):
        a.add_user("x.y.z", GOOD, "superuser")


def test_login_logout_and_the_session_expires(a):
    a.add_user("ram.analyst", GOOD, "analyst")
    token, user = a.login("Ram.Analyst", GOOD)
    assert user["username"] == "ram.analyst" and a.user_for(token)["role"] == "analyst"
    a.clock_.t += auth.SESSION_IDLE_SECONDS + 1                      # unused for too long
    assert a.user_for(token) is None
    token, _ = a.login("ram.analyst", GOOD)
    for _ in range(7):                                                # used every hour, so never idle...
        a.clock_.t += 3600
        assert a.user_for(token) is not None
    a.clock_.t += 3600 + 1                                            # ...but it still ends after 8 hours in all
    assert a.user_for(token) is None
    token, _ = a.login("ram.analyst", GOOD)
    a.logout(token)
    assert a.user_for(token) is None and a.user_for("") is None and a.user_for("garbage") is None


def test_wrong_passwords_lock_the_name_for_five_minutes_without_revealing_which_part_was_wrong(a):
    a.add_user("ram.analyst", GOOD, "analyst")
    for _ in range(auth.LOCK_AFTER):
        with pytest.raises(auth.AuthError, match="user name or password is not right"):
            a.login("ram.analyst", "wrong-password-1")
    with pytest.raises(auth.AuthError, match="Too many"):
        a.login("ram.analyst", GOOD)                                  # even the right one is refused while locked
    with pytest.raises(auth.AuthError, match="user name or password is not right"):
        a.login("nobody.here", "whatever-password")                   # an unknown name gives the same answer
    a.clock_.t += auth.LOCK_SECONDS + 1
    assert a.login("ram.analyst", GOOD)[1]["username"] == "ram.analyst"


def test_disabling_a_person_ends_their_sessions_and_blocks_sign_in(a):
    a.add_user("sita.admin", GOOD, "admin")
    a.add_user("ram.analyst", GOOD, "analyst")
    token, _ = a.login("ram.analyst", GOOD)
    a.set_disabled("ram.analyst", True, by="sita.admin")
    assert a.user_for(token) is None
    with pytest.raises(auth.AuthError):
        a.login("ram.analyst", GOOD)
    a.set_disabled("ram.analyst", False, by="sita.admin")
    assert a.login("ram.analyst", GOOD)


def test_there_is_always_one_active_admin(a):
    a.add_user("sita.admin", GOOD, "admin")
    with pytest.raises(auth.AuthError, match="at least one active admin"):
        a.set_role("sita.admin", "viewer", by="sita.admin")
    with pytest.raises(auth.AuthError, match="at least one active admin"):
        a.set_disabled("sita.admin", True, by="sita.admin")
    a.add_user("hari.admin", GOOD, "admin")
    a.set_role("sita.admin", "engineer", by="hari.admin")
    assert a.public("sita.admin")["role"] == "engineer"


def test_changing_and_resetting_passwords(a):
    a.add_user("ram.analyst", GOOD, "analyst")
    with pytest.raises(auth.AuthError, match="not right"):
        a.change_password("ram.analyst", "wrong-old-one", "another-good-pass-9")
    with pytest.raises(auth.AuthError, match="different"):
        a.change_password("ram.analyst", GOOD, GOOD)
    a.change_password("ram.analyst", GOOD, "another-good-pass-9")
    assert not a.public("ram.analyst")["must_change"]
    with pytest.raises(auth.AuthError):
        a.login("ram.analyst", GOOD)
    a.login("ram.analyst", "another-good-pass-9")
    a.add_user("sita.admin", GOOD, "admin")
    a.reset_password("ram.analyst", "temporary-pass-12", by="sita.admin")
    assert a.public("ram.analyst")["must_change"] and a.login("ram.analyst", "temporary-pass-12")


def test_the_activity_log_records_who_did_what_and_never_the_password(a):
    a.add_user("ram.analyst", GOOD, "analyst", by="sita.admin")
    with pytest.raises(auth.AuthError):
        a.login("ram.analyst", "wrong-password-1", ip="10.0.0.5")
    a.login("ram.analyst", GOOD)
    log = a.activity()
    assert [e["action"] for e in log][:3] == ["login", "login_failed", "user_added"]
    assert log[1]["ip"] == "10.0.0.5" and log[2]["who"] == "sita.admin" and GOOD not in a.audit_path.read_text()


def test_role_ranking():
    assert auth.allowed("admin", "viewer") and auth.allowed("engineer", "analyst") and not auth.allowed("analyst", "engineer")
    assert not auth.allowed("viewer", "analyst") and not auth.allowed("nonsense", "viewer")


def test_cli_users_list_and_role(tmp_path, monkeypatch, capsys):
    from traffic_drl import cli

    monkeypatch.setenv("TRAFFIC_DRL_HOME", str(tmp_path))
    from traffic_drl.auth import Auth
    Auth(tmp_path / "auth").add_user("amit.k", "long-enough-pass", "analyst", "Amit K")
    assert cli.main(["users", "role", "amit.k", "--role", "engineer"]) == 0
    assert cli.main(["users", "list"]) == 0
    assert "amit.k" in capsys.readouterr().out
    assert cli.main(["users", "disable", "nobody"]) == 2
    assert cli.main(["users", "role", "amit.k"]) == 2
