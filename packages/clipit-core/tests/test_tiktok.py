import hashlib
import json
import socket
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from clipit_core import tiktok


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, data):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):  # noqa: N802 — like the real API: the creator query is POST only
        self.server.calls.append((self.command, self.path, None, self.headers.get("Authorization")))
        self.reply(405, {"error": {"code": "method_not_allowed", "message": "Something went wrong."}})

    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append((self.command, self.path, body, self.headers.get("Authorization")))
        if self.path == "/v2/post/publish/creator_info/query/" and not self.server.fail:
            self.reply(200, {"data": {"name": "creator"}, "error": {"code": "ok"}})
        elif self.server.fail:
            self.reply(403, {"error": {"code": "spam_risk", "message": "denied"}})
        else:
            data = {"publish_id": "p1", "upload_url": self.server.url + "/upload"}
            self.reply(200, {"data": data, "error": {"code": "ok"}})

    def do_PUT(self):  # noqa: N802
        data = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.puts.append((self.headers["Content-Range"], data))
        self.reply(201, {})


@pytest.fixture
def server(monkeypatch):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    srv.url = f"http://127.0.0.1:{srv.server_port}"
    srv.calls, srv.puts, srv.fail = [], [], False
    monkeypatch.setattr(tiktok, "API", srv.url)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv
    srv.shutdown()
    srv.server_close()


def test_backend_routes(monkeypatch):
    calls = []
    def request(method, path, body):
        calls.append((method, path, body))
        return 200, {"account": {"id": "x"}, "accounts": [{"id": "x"}], "access_token": "a"}
    monkeypatch.setattr(tiktok.account, "authorized", request)
    tiktok.config()
    assert tiktok.link("c", "v", "r") == {"id": "x"}
    assert tiktok.accounts() == [{"id": "x"}]
    tiktok.unlink("a/b")
    assert tiktok.token("a/b")["access_token"] == "a"
    assert calls == [("GET", "/api/clipit/tiktok/config", None),
                     ("POST", "/api/clipit/tiktok/accounts", {"code": "c", "code_verifier": "v", "redirect_uri": "r"}),
                     ("GET", "/api/clipit/tiktok/accounts", None),
                     ("DELETE", "/api/clipit/tiktok/accounts/a%2Fb", None),
                     ("POST", "/api/clipit/tiktok/accounts/a%2Fb/token", None)]
    monkeypatch.setattr(tiktok.account, "authorized", lambda *a: (409, {"error": "reauth_required"}))
    with pytest.raises(tiktok.TikTokError) as err:
        tiktok.token("x")
    assert (err.value.code, err.value.http_status) == ("reauth_required", 409)


def test_login_state_and_pkce():
    seen = {}
    def browser(url):
        seen.update(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        def callback():
            redirect = seen["redirect_uri"]
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(redirect + "?code=bad&state=wrong", timeout=3)
            query = urllib.parse.urlencode({"code": "c*1", "state": seen["state"]})
            urllib.request.urlopen(redirect + "?" + query, timeout=3).close()
        threading.Thread(target=callback, daemon=True).start()
    code, verifier = tiktok.login("key", "http://127.0.0.1:3455/callback/", ["a", "b"], open_browser=browser)
    assert code == "c*1"
    assert seen["code_challenge"] == hashlib.sha256(verifier.encode()).hexdigest()
    assert seen["scope"] == "a,b"


def test_an_idle_connection_does_not_hold_up_the_callback():
    """A browser opens a spare connection and sends nothing on it: the callback is still answered at once."""
    idle, answered = [], []

    def browser(url):
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        idle.append(socket.create_connection(("127.0.0.1", 3455), timeout=3))
        release = threading.Timer(8, idle[0].close)          # a server stuck on it fails the test instead of hanging
        release.daemon = True
        release.start()

        def callback():
            back = query["redirect_uri"] + "?" + urllib.parse.urlencode({"code": "c1", "state": query["state"]})
            with urllib.request.urlopen(back, timeout=3) as response:
                answered.append(response.status)
        thread = threading.Thread(target=callback, daemon=True)
        thread.start()
        idle.append(thread)

    try:
        code, _ = tiktok.login("key", "http://127.0.0.1:3455/callback/", ["a"], timeout=4, open_browser=browser)
        idle[1].join(timeout=3)
    finally:
        if idle:
            idle[0].close()
    assert code == "c1" and answered == [200]


@pytest.mark.parametrize("answer,said", [({"code": "c1"}, "TikTok sign-in finished. Go back to ClipIt to see the account linked."),
                                         ({"error": "access_denied"}, "Something went wrong")])
def test_the_callback_answers_with_a_page(answer, said):
    pages = []

    def browser(url):
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))

        def callback():
            back = query["redirect_uri"] + "?" + urllib.parse.urlencode({**answer, "state": query["state"]})
            with urllib.request.urlopen(back, timeout=3) as response:
                pages.append((response.headers["Content-Type"], response.read().decode()))
        thread = threading.Thread(target=callback, daemon=True)
        thread.start()
        pages.append(thread)

    if "code" in answer:
        tiktok.login("key", "http://127.0.0.1:3455/callback/", ["a"], timeout=4, open_browser=browser)
    else:
        with pytest.raises(tiktok.TikTokError):
            tiktok.login("key", "http://127.0.0.1:3455/callback/", ["a"], timeout=4, open_browser=browser)
    pages[0].join(timeout=3)
    content_type, page = pages[1]
    assert content_type.startswith("text/html") and said in page


def test_upload_and_error(server, tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"video")
    assert tiktok.creator_info("a") == {"name": "creator"}
    assert server.calls[0][:2] == ("POST", "/v2/post/publish/creator_info/query/")  # the real API refuses GET
    assert tiktok.draft("a", video) == "p1"
    assert "post_info" not in server.calls[1][2]
    assert server.puts == [("bytes 0-4/5", b"video")]
    assert tiktok.publish("a", video, {"title": "hello"}) == "p1"
    assert server.calls[2][2]["post_info"] == {"title": "hello"}
    assert tiktok.status("a", "p1")["publish_id"] == "p1"
    assert all(call[3] == "Bearer a" for call in server.calls)
    server.fail = True
    with pytest.raises(tiktok.TikTokError) as err:
        tiktok.draft("a", video)
    assert (err.value.code, err.value.http_status) == ("spam_risk", 403)
    assert len(server.calls) == 5


def test_chunks():
    for size in (1, 64 * tiktok.MB, 64 * tiktok.MB + 1, 100 * tiktok.MB + 7, 4000 * tiktok.MB):
        chunk_size, parts = tiktok.chunks(size)
        assert len(parts) == size // chunk_size
        assert (parts[0][0], parts[-1][1]) == (0, size - 1)
        assert all(b + 1 == c for (_, b), (c, _) in zip(parts, parts[1:]))
        assert max(b - a + 1 for a, b in parts) <= 64 * tiktok.MB


def test_upload_reports_how_far_it_got(monkeypatch):
    """With `progress`, the body is read in pieces and says its own length."""
    seen = []

    class Answer:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def urlopen(request, timeout):
        assert request.headers["Content-length"] == "6"
        assert request.data.read(4) + request.data.read(4) + request.data.read(4) == b"abcdef"
        return Answer()

    monkeypatch.setattr(tiktok.urllib.request, "urlopen", urlopen)
    tiktok._upload("https://upload.invalid/x", b"abcdef", 10, 16, "video/mp4", lambda done, size: seen.append((done, size)))
    assert seen == [(14, 16), (16, 16)]


def test_on_windows_the_return_address_is_never_shared(monkeypatch):
    monkeypatch.setattr(tiktok.sys, "platform", "win32")
    # a harmless real option stands in for Windows' own: setting it can be seen here
    monkeypatch.setattr(tiktok.socket, "SO_EXCLUSIVEADDRUSE", socket.SO_KEEPALIVE, raising=False)
    with tiktok._CallbackServer(("127.0.0.1", 0), BaseHTTPRequestHandler) as server:
        assert server.allow_reuse_address is False
        assert server.socket.getsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE)
        assert not server.socket.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR)
        with pytest.raises(OSError):
            tiktok._CallbackServer(("127.0.0.1", server.server_port), BaseHTTPRequestHandler)


def test_a_state_with_other_letters_is_just_refused():
    statuses = []

    def browser(url):
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))

        def callback():
            for state in ("\u0447\u0443\u0436\u043e\u0439", query["state"]):
                back = query["redirect_uri"] + "?" + urllib.parse.urlencode({"code": "c1", "state": state})
                try:
                    with urllib.request.urlopen(back, timeout=3) as response:
                        statuses.append(response.status)
                except urllib.error.HTTPError as e:
                    statuses.append(e.code)
                except OSError as e:
                    statuses.append(type(e).__name__)
        threading.Thread(target=callback, daemon=True).start()

    code, _ = tiktok.login("key", "http://127.0.0.1:3455/callback/", ["a"], timeout=8, open_browser=browser)
    assert code == "c1" and statuses[0] == 400
