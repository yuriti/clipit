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
from pathlib import Path

from smtv_core import account as account_mod
from smtv_core import tiktok as tiktok_core

from .models_api import Refused

FILE = "tiktok.json"
VIDEO = {".mp4", ".mov", ".webm"}
POLL_S = 5.0                    # TikTok processes a clip for seconds to minutes
POLL_FOR_S = 15 * 60
FINAL = {"PUBLISH_COMPLETE", "SEND_TO_USER_INBOX", "FAILED"}
TITLE_LIMIT = 2200
CREATOR_FIELDS = ("creator_avatar_url", "creator_username", "creator_nickname", "privacy_level_options", "comment_disabled",
                  "duet_disabled", "stitch_disabled", "max_video_post_duration_sec")
POST_FLAGS = ("disable_comment", "disable_duet", "disable_stitch", "brand_content_toggle", "brand_organic_toggle")
CLIP_ID = re.compile(r"^[\w.-]{1,80}$")


def _code(e: tiktok_core.TikTokError) -> str:
    # our server says «tiktok_failed» and puts TikTok's own code beside it: that one tells the person what to do
    return e.message if e.code == "tiktok_failed" and re.fullmatch(r"[a-z0-9_]{1,80}", e.message) else e.code


def _refused(e: Exception) -> Refused:
    """An error as the page gets it: a stable code and nothing else (a message could carry an address with a token)."""
    if isinstance(e, tiktok_core.TikTokError):
        code = _code(e)
        status = 401 if code == "not_signed_in" else e.http_status if e.http_status in (400, 404, 409, 429, 503) else 502
        return Refused(status, code, code)
    if isinstance(e, account_mod.AccountError):
        return Refused(401 if e.code == "not_signed_in" else 502, e.code, e.code)
    sys.stderr.write(f"smtv serve: tiktok: {type(e).__name__}\n")
    return Refused(500, "internal", "internal")


def _error_code(e: Exception) -> str:
    return _refused(e).code


class TikTokPublish:
    def __init__(self, file_of, folder_of, api=tiktok_core, signed_in=account_mod.signed_in, opener=webbrowser.open):
        """`file_of(tool, job, rel)` and `folder_of(tool, job)` are the app's own resolvers (they refuse what is
        outside the request)."""
        self.file_of, self.folder_of = file_of, folder_of
        self.api, self.signed_in, self.opener = api, signed_in, opener
        self._lock = threading.RLock()
        self._link: dict | None = None
        self._tasks: dict[str, dict] = {}

    def _call(self, fn, *args):
        try:
            return fn(*args)
        except Exception as e:  # noqa: BLE001 — TikTok, our server, the keychain: the page gets a code
            raise _refused(e) from None

    def route(self, method: str, parts: list[str], body: dict | None):
        """`/api/tiktok/<parts>`."""
        body = body or {}
        if method == "GET" and not parts:
            return self.state()
        if method == "GET" and len(parts) == 2 and parts[0] == "publish":
            return self.task(parts[1])
        if method == "GET" and len(parts) == 3 and parts[0] == "jobs":
            return {"clips": self._read(self.folder_of(parts[1], parts[2]))}
        if method == "POST" and parts == ["link"]:
            return self.link()
        if method == "POST" and parts == ["creator"]:
            return self.creator(body)
        if method == "POST" and parts == ["publish"]:
            return self.publish(body)
        if method == "DELETE" and len(parts) == 2 and parts[0] == "accounts":
            self._call(self.api.unlink, parts[1])
            return self.state()
        raise Refused(404, "not_found", "no such action")

    # --- accounts ---------------------------------------------------------------------------------------------------

    def state(self) -> dict:
        link = self._link
        out: dict = {"enabled": None, "audited": False, "signed_in": self.signed_in() is not None, "accounts": [],
               "link": {k: link[k] for k in ("state", "error", "url")} if link else None}
        if not out["signed_in"]:
            return out          # our server is asked only with a StreamMoment sign-in
        try:
            config = self.api.config()
            out.update(enabled=bool(config.get("enabled")), audited=bool(config.get("audited")))
            if out["enabled"]:
                out["accounts"] = self.api.accounts()
        except Exception as e:  # noqa: BLE001
            refused = _refused(e)
            if refused.code == "not_signed_in":
                out["signed_in"] = False
            elif refused.code in ("tiktok_disabled", "not_open") or refused.status == 404:     # a server without TikTok
                out["enabled"] = False
            else:
                raise refused from None
        return out

    def _enabled_config(self) -> dict:
        config = self._call(self.api.config)
        if not config.get("enabled"):
            raise Refused(503, "tiktok_disabled", "tiktok_disabled")
        return config

    def link(self) -> dict:
        """Sign in to TikTok in the browser, in the background; the page follows it through `state`."""
        config = self._enabled_config()
        with self._lock:
            self._cancel_link()
            link: dict = {"state": "waiting", "error": "", "url": "", "cancelled": False}
            thread = threading.Thread(target=self._login, args=(link, config), daemon=True)
            link["thread"], self._link = thread, link
            thread.start()
        return self.state()

    def _login(self, link: dict, config: dict) -> None:
        def open_browser(url: str):
            if link["cancelled"]:
                raise self.api.TikTokError("cancelled")
            link["url"] = url
            self.opener(url)

        try:
            code, verifier = self.api.login(config["client_key"], config["redirect_uri"], config["scopes"],
                                            open_browser=open_browser)
            if link["cancelled"]:
                raise self.api.TikTokError("cancelled")
            self.api.link(code, verifier, config["redirect_uri"])
            link.update(state="done", url="")
        except OSError:        # the one address TikTok returns to is taken
            link.update(state="failed", error="port_busy", url="")
        except Exception as e:  # noqa: BLE001
            link.update(state="failed", error=_error_code(e), url="")

    def _cancel_link(self) -> None:
        """A sign-in still waiting holds TikTok's return address: answer it ourselves with «cancelled»."""
        link = self._link
        if not link or link["state"] != "waiting":
            return
        link["cancelled"] = True
        if link["url"]:
            query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(link["url"]).query))
            back = query.get("redirect_uri", "")
            if back.startswith("http://127.0.0.1:"):
                try:
                    answer = urllib.parse.urlencode({"state": query.get("state", ""), "error": "cancelled"})
                    with urllib.request.urlopen(f"{back}?{answer}", timeout=3):
                        pass
                except OSError:
                    pass       # it ended by itself a moment ago
        link["thread"].join(timeout=5)

    def creator(self, body: dict) -> dict:
        account = str(body.get("account") or "")
        if not account:
            raise Refused(400, "bad_request", "account: a linked TikTok account")
        token = self._call(self.api.token, account)
        info = self._call(self.api.creator_info, token["access_token"])
        return {k: info.get(k) for k in CREATOR_FIELDS}

    # --- publishing -------------------------------------------------------------------------------------------------

    def publish(self, body: dict) -> dict:
        account, tool, job, rel = (body.get(k) for k in ("account", "tool", "job", "file"))
        if not all(isinstance(x, str) and x for x in (account, tool, job, rel)):
            raise Refused(400, "bad_request", "account, tool, job, file")
        path = self.file_of(tool, job, rel)
        if path.suffix.lower() not in VIDEO:
            raise Refused(400, "bad_file", "bad_file")
        clip = str(body.get("clip") or path.stem)
        if not CLIP_ID.match(clip):
            raise Refused(400, "bad_request", "clip")
        config = self._enabled_config()
        # TikTok lets an app it has not approved send drafts only: the page cannot ask for more
        mode = "direct" if config.get("audited") and body.get("mode") == "direct" else "draft"
        post_info = self._post_info(body.get("post_info")) if mode == "direct" else None
        linked = next((a for a in self._call(self.api.accounts) if a.get("id") == account), None)
        if linked is None:
            raise Refused(404, "not_found", "this TikTok account is not linked")
        folder = self.folder_of(tool, job)
        with self._lock:
            # a second press while the same clip is on its way never posts it twice
            for task_id, task in self._tasks.items():
                if task["key"] == (account, path) and task["state"] in ("uploading", "processing"):
                    return {"task": task_id, "mode": task["mode"]}
            task_id = secrets.token_urlsafe(12)
            task = {"key": (account, path), "mode": mode, "state": "uploading", "progress": 0.0, "publish_id": "",
                    "tiktok_status": "", "error": ""}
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

    def task(self, task_id: str) -> dict:
        task = self._tasks.get(task_id)
        if task is None:
            raise Refused(404, "not_found", "no such upload")
        return {k: task[k] for k in ("state", "mode", "progress", "publish_id", "tiktok_status", "error")}

    def _send(self, task: dict, folder: Path, clip: str, entry: dict, path: Path, post_info: dict | None) -> None:
        def progress(done: int, total: int) -> None:
            task["progress"] = round(done / total, 3) if total else 0.0

        account = entry["account"]
        try:
            token = self.api.token(account)["access_token"]
            if post_info is None:
                publish_id = self.api.draft(token, path, progress=progress)
            else:
                publish_id = self.api.publish(token, path, post_info, progress=progress)
        except Exception as e:  # noqa: BLE001
            task.update(state="failed", error=_error_code(e))
            return
        task.update(state="processing", progress=1.0, publish_id=publish_id)
        entry.update(publish_id=publish_id, status="processing", at=int(time.time()))
        self._record(folder, clip, entry)
        self._follow(task, account, publish_id)
        entry["status"] = "failed" if task["state"] == "failed" else task["tiktok_status"] or "unknown"
        self._record(folder, clip, entry)

    def _follow(self, task: dict, account: str, publish_id: str) -> None:
        """Ask TikTok until it says how it ended. The clip is already there: a question that fails is asked again,
        and no answer in time is «could not confirm», never «failed» (sending again could post it twice)."""
        end = time.monotonic() + POLL_FOR_S
        while time.monotonic() < end:
            try:
                answer = self.api.status(self.api.token(account)["access_token"], publish_id)
            except Exception as e:  # noqa: BLE001
                code = _error_code(e)
                if code in ("not_signed_in", "reauth_required", "scope_not_authorized", "access_token_invalid"):
                    break
            else:
                status = str(answer.get("status") or "")
                task["tiktok_status"] = status
                if status in FINAL:
                    if status == "FAILED":
                        task.update(state="failed", error=str(answer.get("fail_reason") or "publish_failed"))
                    else:
                        task["state"] = "done"
                    return
            time.sleep(POLL_S)
        task.update(state="done", tiktok_status="", error="status_unknown")

    # --- what was sent where ----------------------------------------------------------------------------------------

    @staticmethod
    def _read(folder: Path) -> dict:
        try:
            data = json.loads((folder / FILE).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except (OSError, ValueError) as e:
            sys.stderr.write(f"smtv serve: tiktok: {FILE} could not be read: {type(e).__name__}\n")
            return {}
        return data if isinstance(data, dict) else {}

    def _record(self, folder: Path, clip: str, entry: dict) -> None:
        with self._lock:
            data = self._read(folder)
            rows = [r for r in data.get(clip, []) if r.get("publish_id") != entry["publish_id"]]
            data[clip] = [*rows, dict(entry)]
            temp = folder / (FILE + ".tmp")
            try:
                temp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
                os.replace(temp, folder / FILE)
            except OSError as e:       # the request was deleted meanwhile, or a full disk
                sys.stderr.write(f"smtv serve: tiktok: {FILE} could not be written: {type(e).__name__}\n")
