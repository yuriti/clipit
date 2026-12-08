"""TikTok account linking and direct video uploads."""
from __future__ import annotations

import hashlib
import io
import json
import secrets
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import account

AUTH_URL = "https://www.tiktok.com/v2/auth/authorize/"
API = "https://open.tiktokapis.com"
BASE = "/api/smtv/tiktok"
MB = 1_000_000
CHUNK = 32 * MB
TYPES = {".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm"}


class TikTokError(Exception):
    def __init__(self, code: str, http_status: int | None = None, message: str = ""):
        self.code, self.http_status, self.message = code, http_status, message
        super().__init__(message or code)


def _backend(method: str, path: str, body: dict | None = None) -> dict:
    try:
        status_code, answer = account.authorized(method, BASE + path, body)
    except account.AccountError as exc:
        raise TikTokError(exc.code, exc.status, str(exc)) from exc
    if not 200 <= status_code < 300:
        raise TikTokError(str(answer.get("error") or f"http_{status_code}"), status_code,
                          str(answer.get("tiktok_error") or ""))
    return answer


def config() -> dict:
    return _backend("GET", "/config")


def link(code: str, verifier: str, redirect_uri: str) -> dict:
    return _backend("POST", "/accounts", {"code": code, "code_verifier": verifier, "redirect_uri": redirect_uri})["account"]


def accounts() -> list:
    return _backend("GET", "/accounts")["accounts"]


def _account_path(account_id: str) -> str:
    return "/accounts/" + urllib.parse.quote(account_id, safe="")


def unlink(account_id: str) -> None:
    _backend("DELETE", _account_path(account_id))


def token(account_id: str) -> dict:
    return _backend("POST", _account_path(account_id) + "/token")


class _CallbackServer(ThreadingHTTPServer):
    """A taken return address must fail to bind. On Windows SO_REUSEADDR lets a second program bind a port in use."""

    def server_bind(self):
        if sys.platform == "win32":
            self.allow_reuse_address = False
            exclusive = getattr(socket, "SO_EXCLUSIVEADDRUSE", None)
            if exclusive is not None:
                self.socket.setsockopt(socket.SOL_SOCKET, exclusive, 1)
        super().server_bind()


def login(client_key: str, redirect_uri: str, scopes: list[str], *, timeout: float = 300,
          open_browser=None) -> tuple[str, str]:
    verifier, state = secrets.token_hex(32), secrets.token_urlsafe(24)
    result: dict[str, str] = {}

    class Callback(BaseHTTPRequestHandler):
        timeout = 5         # a connection that says nothing is dropped

        def log_message(self, *args):
            pass

        def do_GET(self):  # noqa: N802
            parsed = urllib.parse.urlsplit(self.path)
            query = dict(urllib.parse.parse_qsl(parsed.query))
            valid = parsed.path == "/callback/" and secrets.compare_digest(query.get("state", "").encode(), state.encode())
            title, text = ("Almost done", "TikTok sign-in finished. Go back to Clip It! to see the account linked.") if valid and query.get("code") else \
                ("Not linked", "Something went wrong, go back to Clip It! and try again")
            body = account.DONE_PAGE.format(title=title, text=text).encode("utf-8")
            try:
                self.send_response(200 if valid else 400)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            finally:
                if valid:                   # after the answer: login returns as soon as it sees the result
                    result.update(query)    # a browser that left before reading it has still brought the code

    if redirect_uri != "http://127.0.0.1:3455/callback/":
        raise TikTokError("bad_redirect_uri")
    params = {"client_key": client_key, "redirect_uri": redirect_uri, "scope": ",".join(scopes),
              "state": state, "response_type": "code", "code_challenge": hashlib.sha256(verifier.encode()).hexdigest(),
              "code_challenge_method": "S256"}
    # a thread per connection: a browser may open a spare one first and send nothing on it
    with _CallbackServer(("127.0.0.1", 3455), Callback) as server:
        (open_browser or webbrowser.open)(AUTH_URL + "?" + urllib.parse.urlencode(params))
        end = time.monotonic() + timeout
        while not result and time.monotonic() < end:
            server.timeout = min(1.0, max(0.001, end - time.monotonic()))
            server.handle_request()
    if not result:
        raise TikTokError("login_timeout")
    if not result.get("code"):
        raise TikTokError(result.get("error", "login_failed"), message=result.get("error_description", ""))
    return result["code"], verifier


def _api(access_token: str, path: str, body: dict | None = None) -> dict:
    request = urllib.request.Request(API + path, data=json.dumps(body or {}).encode(),
                                     headers={"Authorization": "Bearer " + access_token, "Content-Type": "application/json; charset=UTF-8"},
                                     method="POST")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw, http_status = response.read(), response.status
    except urllib.error.HTTPError as exc:
        raw, http_status = exc.read(), exc.code
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        raise TikTokError("unreachable", message=str(exc)) from exc
    try:
        answer = json.loads(raw)
        error = answer.get("error") or {}
        if not isinstance(error, dict):
            raise ValueError("invalid error")
        if http_status >= 400 or error.get("code") != "ok":
            raise TikTokError(str(error.get("code") or f"http_{http_status}"), http_status, str(error.get("message") or ""))
        return answer["data"]
    except (ValueError, KeyError, AttributeError, TypeError) as exc:
        raise TikTokError("invalid_response", http_status) from exc


def creator_info(access_token: str) -> dict:
    # TikTok answers this query only to POST (a GET gets a generic error from the real API).
    return _api(access_token, "/v2/post/publish/creator_info/query/")


def chunks(size: int) -> tuple[int, list[tuple[int, int]]]:
    if size <= 64 * MB:
        return size, [(0, size - 1)]
    count = size // CHUNK
    return CHUNK, [(i * CHUNK, size - 1 if i == count - 1 else (i + 1) * CHUNK - 1) for i in range(count)]


class _Counted:
    """The bytes of one chunk, reporting how far they have been read: urllib sends a body like this piece by piece."""

    def __init__(self, data: bytes, report):
        self.data, self.report, self.at = io.BytesIO(data), report, 0

    def read(self, n: int = -1) -> bytes:
        piece = self.data.read(n)
        if piece:
            self.at += len(piece)
            self.report(self.at)
        return piece


def _upload(url: str, data: bytes, first: int, size: int, content_type: str, progress=None) -> None:
    headers = {"Content-Type": content_type, "Content-Range": f"bytes {first}-{first + len(data) - 1}/{size}"}
    if progress:
        headers["Content-Length"] = str(len(data))      # a body read in pieces must say its length itself
    for attempt in range(3):
        body = _Counted(data, lambda sent: progress(first + sent, size)) if progress else data
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers, method="PUT"), timeout=300):
                return
        except urllib.error.HTTPError as exc:
            if exc.code < 500 or attempt == 2:
                raise TikTokError(f"upload_http_{exc.code}", exc.code) from exc
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            raise TikTokError("upload_unreachable", message=str(exc)) from exc
        time.sleep(2 ** attempt)


def _send(access_token: str, path: str | Path, endpoint: str, post_info: dict | None = None,
          progress=None) -> str:
    video = Path(path)
    content_type = TYPES.get(video.suffix.lower())
    if not content_type or not (size := video.stat().st_size):
        raise TikTokError("bad_file")
    chunk_size, parts = chunks(size)
    body = {"source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk_size,
                            "total_chunk_count": len(parts)}}
    if post_info is not None:
        body["post_info"] = post_info
    with video.open("rb") as file:
        result = _api(access_token, endpoint, body)
        for first, last in parts:
            data = file.read(last - first + 1)
            if len(data) != last - first + 1:
                raise TikTokError("file_changed")
            _upload(result["upload_url"], data, first, size, content_type, progress)
    return result["publish_id"]


def publish(access_token: str, path: str | Path, post_info: dict, *, progress=None) -> str:
    """`progress(sent_bytes, total_bytes)` is called while the file goes up."""
    return _send(access_token, path, "/v2/post/publish/video/init/", post_info, progress)


def draft(access_token: str, path: str | Path, *, progress=None) -> str:
    return _send(access_token, path, "/v2/post/publish/inbox/video/init/", progress=progress)


def status(access_token: str, publish_id: str) -> dict:
    return _api(access_token, "/v2/post/publish/status/fetch/", {"publish_id": publish_id})
