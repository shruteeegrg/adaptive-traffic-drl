"""Who may do what: local accounts, roles, sessions and an audit trail for Signal Studio.

Design (kept deliberately small, standard library only):

  * Accounts live in `<workspace>/auth/users.json` (written atomically, readable only by the owner). Passwords are
    stored as scrypt hashes with a random salt, never as text.
  * Two roles. Anyone can create an account (always a `user`): users watch the demo, test and train.
        user      use the whole demo
        admin     only the admin pages: see the people, change roles (the only way to make another admin), read the activity log
    Accounts made under the older four-role scheme (viewer, analyst, engineer) are read as `user`.
  * Sessions are random tokens kept on the server (only a hash of the token is stored); the browser holds the token in
    an HttpOnly, SameSite=Strict cookie. They end after 8 hours, or after 2 hours without use.
  * Five wrong passwords for a name lock that name for five minutes.
  * Every sign-in, plan, approval and change to people is appended to `<workspace>/auth/audit.jsonl`.
  * With no accounts at all the app runs open, as it always did, and says so on screen. Creating the first account (an
    admin) turns sign-in on. Setting TRAFFIC_DRL_AUTH=required refuses to start without any account.
"""

import hashlib
import hmac
import json
import os
import re
import secrets
import tempfile
import threading
import time
from pathlib import Path

ROLES = ("user", "admin")
RANK = {r: i for i, r in enumerate(ROLES)}
ROLE_TEXT = {"user": "Can watch the live demo, test and train agents", "admin": "Manages people and roles; reads the activity log"}

SESSION_MAX_SECONDS = 8 * 3600
SESSION_IDLE_SECONDS = 2 * 3600
LOCK_AFTER = 5
LOCK_SECONDS = 300
MIN_PASSWORD = 10
MAX_ACCOUNTS = 500
SIGNUPS_PER_HOUR = 10
USERNAME = re.compile(r"^[a-z0-9][a-z0-9._-]{2,39}$")
COMMON = {"password", "password1", "1234567890", "qwertyuiop", "letmein123", "welcome123", "admin12345", "traffic123", "kathmandu1",
          "nepal12345", "signalstudio"}
_SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}


class AuthError(ValueError):
    """Something the person can fix (a weak password, a name already taken); the message says what."""


def _hash(password: str, salt: bytes) -> str:
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, **_SCRYPT).hex()


def check_password_strength(password: str, username: str = "") -> None:
    if len(password) < MIN_PASSWORD:
        raise AuthError(f"The password must be at least {MIN_PASSWORD} characters long.")
    if password.lower() in COMMON or (username and username.lower() in password.lower()):
        raise AuthError("That password is too easy to guess. Do not use common words or your own name.")
    if len(set(password)) < 5:
        raise AuthError("That password repeats the same few characters. Use a longer mix.")


class Auth:
    """Accounts, sessions and the activity log under one folder."""

    def __init__(self, folder: Path, clock=time.time):
        self.dir = Path(folder)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.users_path, self.audit_path = self.dir / "users.json", self.dir / "audit.jsonl"
        self.clock = clock
        self._lock = threading.RLock()
        self._sessions = {}          # sha256(token) -> {"user", "created", "seen"}
        self._failures = {}          # username -> {"count", "until"}
        self._signups = {}           # ip -> times of recent sign-ups

    # ---------------------------------------------------------------------------------------------- accounts
    def _read(self) -> dict:
        try:
            return json.loads(self.users_path.read_text())
        except (OSError, ValueError):
            return {}

    def _write(self, users: dict) -> None:
        fd, tmp = tempfile.mkstemp(dir=self.dir)
        with os.fdopen(fd, "w") as f:
            json.dump(users, f, indent=2)
        os.chmod(tmp, 0o600)
        os.replace(tmp, self.users_path)

    def enabled(self) -> bool:
        """Sign-in is on once any account exists."""
        return bool(self._read())

    def admin_count(self) -> int:
        return sum(1 for u in self._read().values() if u["role"] == "admin" and not u.get("disabled"))

    def add_user(self, username: str, password: str, role: str, display_name: str = "", must_change: bool = True, by: str = "cli") -> dict:
        username = username.strip().lower()
        if not USERNAME.match(username):
            raise AuthError("The user name must be 3 to 40 characters: lower-case letters, digits, '.', '_' or '-'.")
        if role not in ROLES:
            raise AuthError(f"The role must be one of {', '.join(ROLES)}.")
        check_password_strength(password, username)
        with self._lock:
            users = self._read()
            if username in users:
                raise AuthError("That user name is already taken.")
            salt = secrets.token_bytes(16)
            users[username] = {"role": role, "name": (display_name or username).strip()[:60], "salt": salt.hex(), "hash": _hash(password, salt),
                               "must_change": bool(must_change), "disabled": False, "created": self.clock()}
            self._write(users)
        self.log(by, "user_added", username, role=role)
        return self.public(username)

    def public(self, username: str) -> dict:
        u = self._read().get(username)
        if not u:
            return {}
        return {"username": username, "role": "admin" if u["role"] == "admin" else "user", "name": u["name"], "disabled": bool(u.get("disabled")),
                "must_change": bool(u.get("must_change")), "created": u.get("created")}

    def list_users(self) -> list:
        return sorted((self.public(n) for n in self._read()), key=lambda u: u["username"])

    def sign_up(self, username: str, password: str, display_name: str = "", ip: str = "") -> dict:
        """Anyone may create an account; it is always a plain user. Admins are made only by an admin changing a role."""
        with self._lock:
            if len(self._read()) >= MAX_ACCOUNTS:
                raise AuthError("This server has reached its limit of accounts. Ask the admin.")
            recent = [t for t in self._signups.get(ip, []) if t > self.clock() - 3600]
            if ip and len(recent) >= SIGNUPS_PER_HOUR:
                raise AuthError("Too many accounts were created from this computer. Try again later.")
            out = self.add_user(username, password, "user", display_name, must_change=False, by=username)
            if ip:
                self._signups[ip] = recent + [self.clock()]
        return out

    def _edit(self, username: str, by: str, action: str, **changes) -> dict:
        with self._lock:
            users = self._read()
            if username not in users:
                raise AuthError("No such user.")
            was = users[username]
            future_role = changes.get("role", was["role"])
            future_off = changes.get("disabled", was.get("disabled", False))
            if was["role"] == "admin" and not was.get("disabled") and (future_role != "admin" or future_off):
                if self.admin_count() <= 1:
                    raise AuthError("There must always be at least one active admin.")
            was.update(changes)
            self._write(users)
        self.log(by, action, username, **{k: v for k, v in changes.items() if k in ("role", "disabled")})
        if changes.get("disabled"):
            self.end_sessions(username)
        return self.public(username)

    def set_role(self, username: str, role: str, by: str) -> dict:
        if role not in ROLES:
            raise AuthError(f"The role must be one of {', '.join(ROLES)}.")
        return self._edit(username, by, "role_changed", role=role)

    def set_disabled(self, username: str, disabled: bool, by: str) -> dict:
        return self._edit(username, by, "user_disabled" if disabled else "user_enabled", disabled=bool(disabled))

    def reset_password(self, username: str, new_password: str, by: str) -> dict:
        check_password_strength(new_password, username)
        salt = secrets.token_bytes(16)
        out = self._edit(username, by, "password_reset", salt=salt.hex(), hash=_hash(new_password, salt), must_change=True)
        self.end_sessions(username)
        self._failures.pop(username, None)
        return out

    def change_password(self, username: str, old: str, new: str) -> None:
        if self.verify(username, old) is None:
            raise AuthError("The current password is not right.")
        if hmac.compare_digest(old, new):
            raise AuthError("The new password must be different from the current one.")
        check_password_strength(new, username)
        salt = secrets.token_bytes(16)
        self._edit(username, username, "password_changed", salt=salt.hex(), hash=_hash(new, salt), must_change=False)

    def verify(self, username: str, password: str):
        """The account when name and password are right and the account is on, else None. Always does the same work."""
        u = self._read().get(username.strip().lower())
        salt = bytes.fromhex(u["salt"]) if u else b"\0" * 16
        given = _hash(password, salt)
        good = hmac.compare_digest(given, u["hash"]) if u else False
        return username.strip().lower() if (u and good and not u.get("disabled")) else None

    # ---------------------------------------------------------------------------------------------- sessions
    def login(self, username: str, password: str, ip: str = ""):
        """(token, user) on success. Raises AuthError with a message that does not reveal which part was wrong."""
        name = username.strip().lower()
        now = self.clock()
        with self._lock:
            f = self._failures.get(name)
            if f and f["until"] > now:
                self.log(name, "login_blocked", name, ip=ip)
                raise AuthError(f"Too many wrong passwords. Try again in {int((f['until'] - now) // 60) + 1} minutes, or ask an admin to reset it.")
        user = self.verify(name, password)
        if user is None:
            with self._lock:
                f = self._failures.setdefault(name, {"count": 0, "until": 0})
                f["count"] += 1
                if f["count"] >= LOCK_AFTER:
                    f["until"], f["count"] = now + LOCK_SECONDS, 0
                    self.log(name, "locked", name, ip=ip)
            self.log(name, "login_failed", name, ip=ip)
            raise AuthError("The user name or password is not right.")
        with self._lock:
            self._failures.pop(name, None)
            token = secrets.token_urlsafe(32)
            self._sessions[hashlib.sha256(token.encode()).hexdigest()] = {"user": user, "created": now, "seen": now}
        self.log(user, "login", user, ip=ip)
        return token, self.public(user)

    def user_for(self, token: str):
        """The public account for a session token, or None if it is unknown, expired, or the account was switched off."""
        if not token:
            return None
        key, now = hashlib.sha256(token.encode()).hexdigest(), self.clock()
        with self._lock:
            s = self._sessions.get(key)
            if not s or now - s["created"] > SESSION_MAX_SECONDS or now - s["seen"] > SESSION_IDLE_SECONDS:
                self._sessions.pop(key, None)
                return None
            u = self.public(s["user"])
            if not u or u["disabled"]:
                self._sessions.pop(key, None)
                return None
            s["seen"] = now
            return u

    def logout(self, token: str) -> None:
        with self._lock:
            s = self._sessions.pop(hashlib.sha256((token or "").encode()).hexdigest(), None)
        if s:
            self.log(s["user"], "logout", s["user"])

    def end_sessions(self, username: str) -> None:
        with self._lock:
            for k in [k for k, s in self._sessions.items() if s["user"] == username]:
                del self._sessions[k]

    # ---------------------------------------------------------------------------------------------- activity log
    def log(self, who: str, action: str, target: str = "", **extra) -> None:
        line = json.dumps({"at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.clock())), "who": who, "action": action,
                           "target": target, **{k: v for k, v in extra.items() if v not in ("", None)}}, ensure_ascii=False)
        with self._lock, open(self.audit_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def activity(self, limit: int = 200) -> list:
        try:
            lines = self.audit_path.read_text(encoding="utf-8").splitlines()
        except OSError:
            return []
        out = []
        for ln in lines[-limit:]:
            try:
                out.append(json.loads(ln))
            except ValueError:
                continue
        return list(reversed(out))


def allowed(role: str, needed: str) -> bool:
    return RANK.get(role, -1) >= RANK[needed]
