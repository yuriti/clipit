"""TikTok publishing for the window: the routes under `/api/tiktok`, the sign-in in progress and the uploads.

TikTok itself and our server are `smtv_core.tiktok`; nothing here keeps or returns a token. A finished request keeps
what was sent where in `tiktok.json` in its folder: {clip id: [{account, display_name, mode, publish_id, status, at}]}.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import sys
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from pathlib import Path

from smtv_core import account as account_mod
from smtv_core import tiktok as tiktok_core

from .models_api import Refused

FILE = "tiktok.json"
POLL_S = 5.0                    # TikTok processes a clip for seconds to minutes
POLL_FOR_S = 15 * 60
POLL_REFUSALS = 3               # this many «no» (4xx) in a row about one upload: asking on will not change it
TOKEN_SPARE_S = 60              # a token this close to its end is asked again
TOKEN_KEEP_S = 5 * 60           # kept this long when its end is not said
KEEP_TASKS_S = 3600             # a finished upload is remembered for the window this long
AUTH = ("not_signed_in", "reauth_required", "scope_not_authorized", "access_token_invalid", "token_unreadable")
SENT = {"PUBLISH_COMPLETE", "SEND_TO_USER_INBOX"}
TITLE_LIMIT = 2200
CREATOR_FIELDS = ("creator_avatar_url", "creator_username", "creator_nickname", "privacy_level_options", "comment_disabled",
                  "duet_disabled", "stitch_disabled", "max_video_post_duration_sec")
POST_FLAGS = ("disable_comment", "disable_duet", "disable_stitch", "brand_content_toggle", "brand_organic_toggle")
CLIP_ID = re.compile(r"[\w.-]{1,80}")


def _code(e: tiktok_core.TikTokError) -> str:
    # our server says «tiktok_failed» and puts TikTok's own code beside it: that one tells the person what to do
    return e.message if e.code == "tiktok_failed" and re.fullmatch(r"[a-z0-9_]{1,80}", e.message) else e.code


def _log(line: str) -> None:
    sys.stderr.write(f"smtv serve: tiktok: {line}\n")


def _safe(value) -> str:
    """An id for the log: one word, whatever the page sent."""
    return re.sub(r"[^\w.-]", "?", str(value))[:80]


def _refused(e: Exception, where: str) -> Refused:
    """An error as the page gets it: a stable code and nothing else (a message could carry an address with a token).
    `where` (the action and the account) goes to the log with an error nobody expected."""
    if isinstance(e, tiktok_core.TikTokError):
        code = _code(e)
        status = 401 if code == "not_signed_in" else e.http_status if e.http_status in (400, 404, 409, 429, 503) else 502
        return Refused(status, code, code)
    if isinstance(e, account_mod.AccountError):
        return Refused(401 if e.code == "not_signed_in" else 502, e.code, e.code)
    _log(f"{where}: {type(e).__name__}")
    return Refused(500, "internal", "internal")


def _token_until(token: dict) -> float:
    """The unix time until which this token is used again."""
    try:
        return datetime.fromisoformat(str(token["expires_at"]).replace("Z", "+00:00")).timestamp() - TOKEN_SPARE_S
    except (KeyError, ValueError):
        return time.time() + TOKEN_KEEP_S


class TikTokPublish:
    def __init__(self, file_of, folder_of, api=tiktok_core, signed_in=account_mod.signed_in, opener=webbrowser.open,
                 in_docker=lambda: False):
        """`file_of(tool, job, rel)` and `folder_of(tool, job)` are the app's own resolvers (they refuse what is
        outside the request)."""
        self.file_of, self.folder_of = file_of, folder_of
        self.api, self.signed_in, self.opener, self.in_docker = api, signed_in, opener, in_docker
        self._lock = threading.RLock()
        self._link: dict | None = None
        self._tasks: dict[str, dict] = {}

    def _call(self, where: str, fn, *args):
        try:
            return fn(*args)
        except Exception as e:  # noqa: BLE001 — TikTok, our server, the keychain: the page gets a code
            raise _refused(e, where) from None

    def route(self, method: str, parts: list[str], body: dict | None):
        """`/api/tiktok/<parts>`."""
        body = body or {}
        if method == "GET" and not parts:
            return self.state()
        if method == "GET" and parts == ["here"]:
            # whether to offer publishing at all, from this computer alone: our server is asked only once the panel opens
            return {"publish": self.signed_in() is not None and not self.in_docker()}
        if method == "GET" and len(parts) == 2 and parts[0] == "publish":
            return self.task(parts[1])
        if method == "GET" and len(parts) == 3 and parts[0] == "jobs":
            folder = self.folder_of(parts[1], parts[2])
            with self._lock:
                return {"clips": self._call("jobs", self._read, folder)}
        if method == "POST" and parts == ["link"]:
            return self.link()
        if method == "POST" and parts == ["creator"]:
            return self.creator(body)
        if method == "POST" and parts == ["publish"]:
            return self.publish(body)
        if method == "DELETE" and len(parts) == 2 and parts[0] == "accounts":
            self._call(f"unlink account={_safe(parts[1])}", self.api.unlink, parts[1])
            return self.state()
        raise Refused(404, "not_found", "no such action")

    # --- accounts ---------------------------------------------------------------------------------------------------

    def state(self) -> dict:
        link = self._link
        shown = {k: link[k] for k in ("state", "error", "url")} if link else None
        if shown and shown["state"] == "finishing":
            shown["state"] = "waiting"       # the page waits on: the account is being saved
        out: dict = {"enabled": None, "audited": False, "signed_in": self.signed_in() is not None, "accounts": [],
               "in_docker": self.in_docker(),     # TikTok returns to this computer's own address: no linking from a container
               "link": shown}
        if not out["signed_in"]:
            return out          # our server is asked only with a StreamMoment sign-in
        try:
            config = self.api.config()
            out.update(enabled=bool(config.get("enabled")), audited=bool(config.get("audited")))
            if out["enabled"]:
                out["accounts"] = self.api.accounts()
        except Exception as e:  # noqa: BLE001
            refused = _refused(e, "state")
            if refused.code == "not_signed_in":
                out["signed_in"] = False
            elif refused.code in ("tiktok_disabled", "not_open") or refused.status == 404:     # a server without TikTok
                out["enabled"] = False
            else:
                raise refused from None
        return out

    def _enabled_config(self) -> dict:
        config = self._call("config", self.api.config)
        if not config.get("enabled"):
            raise Refused(503, "tiktok_disabled", "tiktok_disabled")
        return config

    def link(self) -> dict:
        """Sign in to TikTok in the browser, in the background; the page follows it through `state`."""
        config = self._enabled_config()
        old = self._link
        self._cancel_link(old)        # outside the lock: it waits for the old sign-in to let go
        with self._lock:
            if self._link is old:     # else another press has just started one
                link: dict = {"state": "waiting", "error": "", "url": "", "cancelled": False}
                thread = threading.Thread(target=self._login, args=(link, config), daemon=True)
                link["thread"], self._link = thread, link
                thread.start()
        return self.state()

    def _login(self, link: dict, config: dict) -> None:
        def open_browser(url: str):
            with self._lock:        # one step: a cancel either is seen here or finds the address
                if link["cancelled"]:
                    raise self.api.TikTokError("cancelled")
                link["url"] = url
            self.opener(url)

        try:
            try:
                code, verifier = self.api.login(config["client_key"], config["redirect_uri"], config["scopes"],
                                                open_browser=open_browser)
            except OSError as e:        # the one address TikTok returns to is taken
                _log(f"link: {type(e).__name__}")
                link.update(state="failed", error="port_busy", url="")
                return
            with self._lock:        # one step: past it, a cancel is too late and leaves this sign-in alone
                if link["cancelled"]:
                    raise self.api.TikTokError("cancelled")
                link.update(state="finishing", url="")      # TikTok's address is free again
            self.api.link(code, verifier, config["redirect_uri"])
            link.update(state="done", url="")
        except Exception as e:  # noqa: BLE001
            link.update(state="failed", error=_refused(e, "link").code, url="")

    def _cancel_link(self, link: dict | None) -> None:
        """A sign-in still waiting holds TikTok's return address: answer it ourselves with «cancelled»."""
        if not link:
            return
        with self._lock:
            if link["state"] != "waiting":
                return
            link["cancelled"] = True
            url = link["url"]
        if url:
            query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
            back = query.get("redirect_uri", "")
            if back.startswith("http://127.0.0.1:"):
                try:
                    answer = urllib.parse.urlencode({"state": query.get("state", ""), "error": "cancelled"})
                    with urllib.request.urlopen(f"{back}?{answer}", timeout=3):
                        pass
                except OSError as e:     # it ended by itself a moment ago; if not, the join below tells
                    _log(f"link cancel: {type(e).__name__}")
        link["thread"].join(timeout=5)
        if link["thread"].is_alive():
            _log("link cancel: the earlier sign-in still holds its address")
            raise Refused(409, "port_busy", "port_busy")

    def creator(self, body: dict) -> dict:
        account = str(body.get("account") or "")
        if not account:
            raise Refused(400, "bad_request", "account: a linked TikTok account")
        where = f"creator account={_safe(account)}"
        info = self._call(where, lambda: self.api.creator_info(self.api.token(account)["access_token"]))
        return {k: info.get(k) for k in CREATOR_FIELDS}

    # --- publishing -------------------------------------------------------------------------------------------------

    def publish(self, body: dict) -> dict:
        account, tool, job, rel = (body.get(k) for k in ("account", "tool", "job", "file"))
        if not all(isinstance(x, str) and x for x in (account, tool, job, rel)):
            raise Refused(400, "bad_request", "account, tool, job, file")
        path = self.file_of(tool, job, rel)
        if path.suffix.lower() not in tiktok_core.TYPES:
            raise Refused(400, "bad_file", "bad_file")
        clip = str(body.get("clip") or path.stem)
        if not CLIP_ID.fullmatch(clip):
            raise Refused(400, "bad_request", "clip")
        config = self._enabled_config()
        # TikTok lets an app it has not approved send drafts only: the page cannot ask for more
        mode = "direct" if config.get("audited") and body.get("mode") == "direct" else "draft"
        post_info = self._post_info(body.get("post_info")) if mode == "direct" else None
        accounts = self._call(f"publish account={_safe(account)}", self.api.accounts)
        linked = next((a for a in accounts if a.get("id") == account), None)
        if linked is None:
            raise Refused(404, "not_found", "this TikTok account is not linked")
        folder = self.folder_of(tool, job)
        with self._lock:
            self._prune()
            # a second press while the same clip is on its way never posts it twice
            for task_id, task in self._tasks.items():
                if task["key"] == (account, path) and task["state"] in ("uploading", "processing"):
                    return {"task": task_id, "mode": task["mode"]}
            task_id = secrets.token_urlsafe(12)
            task = {"id": task_id, "key": (account, path), "mode": mode, "state": "uploading", "progress": 0.0,
                    "publish_id": "", "tiktok_status": "", "error": "", "unrecorded": False, "ended": None}
            self._tasks[task_id] = task
        entry = {"account": account, "display_name": linked.get("display_name") or "", "mode": mode}
        threading.Thread(target=self._send, args=(task, folder, clip, entry, path, post_info), daemon=True).start()
        return {"task": task_id, "mode": mode}

    @staticmethod
    def _post_info(given) -> dict:
        """Exactly TikTok's fields, each chosen by the person: no default privacy, nothing added."""
        if not isinstance(given, dict):
            raise Refused(400, "bad_request", "post_info")
        title, privacy = given.get("title", ""), given.get("privacy_level")
        if not isinstance(title, str) or len(title.encode("utf-16-le")) // 2 > TITLE_LIMIT:
            raise Refused(400, "bad_request", "post_info.title")
        if not isinstance(privacy, str) or not privacy:
            raise Refused(400, "privacy_required", "post_info.privacy_level")
        if any(not isinstance(given.get(k), bool) for k in POST_FLAGS):
            raise Refused(400, "bad_request", "post_info")
        if given["brand_content_toggle"] and privacy == "SELF_ONLY":
            raise Refused(400, "branded_private", "branded_private")
        return {"title": title, "privacy_level": privacy, **{k: given[k] for k in POST_FLAGS}}

    def _prune(self) -> None:
        old = time.monotonic() - KEEP_TASKS_S
        with self._lock:
            for task_id in [i for i, t in self._tasks.items() if t["ended"] is not None and t["ended"] < old]:
                del self._tasks[task_id]

    def task(self, task_id: str) -> dict:
        self._prune()
        task = self._tasks.get(task_id)
        if task is None:
            raise Refused(404, "not_found", "no such upload")
        return {k: task[k] for k in ("state", "mode", "progress", "publish_id", "tiktok_status", "error", "unrecorded")}

    def _send(self, task: dict, folder: Path, clip: str, entry: dict, path: Path, post_info: dict | None) -> None:
        try:
            self._upload_and_follow(task, folder, clip, entry, path, post_info)
        except Exception as e:  # noqa: BLE001 — never «processing» for ever
            _log(f"task={task['id']} clip={clip} account={_safe(entry['account'])}: {type(e).__name__}")
            if task["state"] not in ("done", "failed"):
                # a clip that may be at TikTok already is never called «failed»
                task.update(state="done", tiktok_status="", error="status_unknown")
        finally:
            task["ended"] = time.monotonic()

    def _upload_and_follow(self, task: dict, folder: Path, clip: str, entry: dict, path: Path,
                           post_info: dict | None) -> None:
        def progress(done: int, total: int) -> None:
            task["progress"] = round(done / total, 3) if total else 0.0

        account = entry["account"]
        who = f"task={task['id']} clip={clip} account={_safe(account)}"
        try:
            token = self.api.token(account)
            if post_info is None:
                publish_id = self.api.draft(token["access_token"], path, progress=progress)
            else:
                publish_id = self.api.publish(token["access_token"], path, post_info, progress=progress)
        except Exception as e:  # noqa: BLE001
            code = _refused(e, who).code
            _log(f"{who}: upload failed: {code}")
            entry.update(publish_id="", status="failed", at=int(time.time()))
            task["unrecorded"] = not self._record(folder, clip, entry)
            task.update(state="failed", error=code)
            return
        entry.update(publish_id=publish_id, status="processing", at=int(time.time()))
        task["unrecorded"] = not self._record(folder, clip, entry)
        task.update(state="processing", progress=1.0, publish_id=publish_id)
        try:
            state, error, status = self._follow(who, account, publish_id, token, task)
        except Exception as e:  # noqa: BLE001 — the record still gets its end; the clip may be at TikTok already
            _log(f"{who}: {type(e).__name__}")
            state, error, status = "done", "status_unknown", ""
        entry["status"] = "failed" if state == "failed" else status or "unknown"
        task["unrecorded"] = not self._record(folder, clip, entry)
        task.update(state=state, error=error, tiktok_status=status)

    def _follow(self, who: str, account: str, publish_id: str, token: dict, task: dict) -> tuple[str, str, str]:
        """Ask TikTok until it says how it ended: (state, error, TikTok's status). The clip is already there: a question
        that fails is asked again, and no answer is «could not confirm», never «failed» (sending again could post it
        twice)."""
        end = time.monotonic() + POLL_FOR_S
        cached: dict | None = token
        until = _token_until(token)
        last, refusals = "", 0
        while time.monotonic() < end:
            try:
                if cached is None or time.time() >= until:
                    cached = self.api.token(account)
                    until = _token_until(cached)
                answer = self.api.status(cached["access_token"], publish_id)
                if not isinstance(answer, dict):
                    raise self.api.TikTokError("invalid_response")
            except Exception as e:  # noqa: BLE001
                code = _refused(e, who).code
                if code != last:
                    _log(f"{who}: status: {code}")
                    last = code
                http = getattr(e, "http_status", None) or getattr(e, "status", None)
                refusals = refusals + 1 if http and 400 <= http < 500 and http != 429 else 0
                if code == "access_token_invalid" and refusals == 1:
                    cached = None          # it ended early: one new one
                elif code in AUTH or refusals >= POLL_REFUSALS:
                    break
            else:
                last, refusals = "", 0
                status = str(answer.get("status") or "")
                task["tiktok_status"] = status
                if status == "FAILED":
                    reason = str(answer.get("fail_reason") or "publish_failed")
                    _log(f"{who}: TikTok refused the video: {_safe(reason)}")
                    return "failed", reason, status
                if status in SENT:
                    return "done", "", status
            time.sleep(POLL_S)
        _log(f"{who}: how it ended is not known")
        return "done", "status_unknown", ""

    # --- what was sent where ----------------------------------------------------------------------------------------

    @staticmethod
    def _read(folder: Path, set_aside: bool = False) -> dict:
        """The record, {} when there is none or it is damaged. With `set_aside` (before writing) a damaged one is kept as
        `tiktok.json.bad`, never written over; without it no file is touched (GET requests change nothing).
        OSError: it is there and cannot be read (or set aside)."""
        file = folder / FILE
        try:
            raw = file.read_bytes()
        except FileNotFoundError:
            return {}
        try:
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict) or any(not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows)
                                                 for rows in data.values()):
                raise ValueError("not the record")
        except ValueError:
            if not set_aside:
                _log(f"{FILE} is damaged")
                return {}
            bad = folder / (FILE + ".bad")
            if bad.exists():
                bad = folder / f"{FILE}.{time.time_ns()}.bad"
            os.replace(file, bad)
            _log(f"{FILE} is damaged: kept as {bad.name}")
            return {}
        return data

    def _record(self, folder: Path, clip: str, entry: dict) -> bool:
        """False: not written (said in the log, and the window says so)."""
        with self._lock:
            try:
                data = self._read(folder, set_aside=True)
                rows = [r for r in data.get(clip, []) if not entry["publish_id"] or r.get("publish_id") != entry["publish_id"]]
                data[clip] = [*rows, dict(entry)]
                temp = folder / (FILE + ".tmp")
                temp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
                os.replace(temp, folder / FILE)
            except OSError as e:       # the request was deleted meanwhile, a full disk, no access
                _log(f"{FILE} not written (clip={clip} status={entry['status']}): {type(e).__name__}")
                return False
        return True
