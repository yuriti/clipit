"""The window's TikTok routes and uploads, with a fake `smtv_core.tiktok`."""
import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pytest
from smtv_core.tiktok import TikTokError

from smtv import phone, serve, tiktok_publish
from smtv.models_api import Refused

SECRET = "act.not-for-the-page"
POST = {"title": "A clip #fun", "privacy_level": "PUBLIC_TO_EVERYONE", "disable_comment": True, "disable_duet": True,
        "disable_stitch": True, "brand_content_toggle": False, "brand_organic_toggle": False}


class Fake:
    TikTokError = TikTokError

    def __init__(self, audited=False, enabled=True):
        self.cfg = {"enabled": enabled, "audited": audited, "client_key": "k", "scopes": ["video.upload"],
                    "redirect_uri": "http://127.0.0.1:3455/callback/"}
        self.sent, self.linked, self.unlinked = [], [], []
        self.statuses = [{"status": "PROCESSING_UPLOAD"}, {"status": "SEND_TO_USER_INBOX"}]
        self.fail = {}

    def _maybe(self, name):
        if name in self.fail:
            raise self.fail[name]

    def config(self):
        self._maybe("config")
        return self.cfg

    def accounts(self):
        return [{"id": "a1", "display_name": "Nick", "avatar_url": "", "needs_reauth": False}]

    def token(self, account_id):
        self._maybe("token")
        return {"access_token": SECRET}

    def creator_info(self, token):
        self._maybe("creator_info")
        return {"creator_nickname": "Nick", "privacy_level_options": ["SELF_ONLY"], "max_video_post_duration_sec": 60,
                "extra": "dropped"}

    def publish(self, token, path, post_info, *, progress=None):
        self._maybe("publish")
        progress(5, 10)
        self.sent.append(("direct", Path(path).name, post_info))
        return "p-direct"

    def draft(self, token, path, *, progress=None):
        self._maybe("draft")
        self.sent.append(("draft", Path(path).name, None))
        return "p-draft"

    def status(self, token, publish_id):
        self._maybe("status")
        return self.statuses.pop(0) if len(self.statuses) > 1 else self.statuses[0]

    def unlink(self, account_id):
        self.unlinked.append(account_id)

    def login(self, client_key, redirect_uri, scopes, *, open_browser=None):
        open_browser("https://example.invalid/auth")
        self._maybe("login")
        return "code", "verifier"

    def link(self, code, verifier, redirect_uri):
        self.linked.append(code)


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(tiktok_publish, "POLL_S", 0.001)


@pytest.fixture
def job(tmp_path):
    (tmp_path / "clips").mkdir()
    (tmp_path / "clips" / "c1.mp4").write_bytes(b"video")
    (tmp_path / "notes.txt").write_text("x")
    return tmp_path


def make(job, fake, signed_in=True):
    def file_of(tool, name, rel):
        target = (job / rel).resolve()
        if job.resolve() not in target.parents or not target.is_file():
            raise Refused(404, "no_file", "no_file")
        return target

    return tiktok_publish.TikTokPublish(file_of, lambda tool, name: job, api=fake, opener=lambda url: None,
                                        signed_in=lambda: {"name": "me"} if signed_in else None)


def wait(done):
    end = time.monotonic() + 5
    while not done():
        assert time.monotonic() < end
        time.sleep(0.005)


def send(pub, **over):
    body = {"account": "a1", "tool": "vodcut", "job": "j", "file": "clips/c1.mp4", "clip": "c1", "mode": "direct",
            "post_info": dict(POST), **over}
    return pub.route("POST", ["publish"], body)


def finished(pub, task):
    wait(lambda: pub.route("GET", ["publish", task], None)["state"] in ("done", "failed"))
    return pub.route("GET", ["publish", task], None)


def recorded(pub, job, status):
    wait(lambda: [r["status"] for r in pub.route("GET", ["jobs", "vodcut", "j"], None)["clips"].get("c1", [])] == [status])
    return json.loads((job / "tiktok.json").read_text())["c1"][0]


def test_state_without_a_streammoment_sign_in_never_asks_the_server(job):
    fake = Fake()
    fake.fail["config"] = AssertionError("asked")
    state = make(job, fake, signed_in=False).route("GET", [], None)
    assert state["signed_in"] is False and state["accounts"] == [] and state["enabled"] is None and state["in_docker"] is False


def test_state_lists_accounts_and_hides_them_when_disabled(job):
    assert make(job, Fake()).state()["accounts"][0]["id"] == "a1"
    off = make(job, Fake(enabled=False)).state()
    assert off["enabled"] is False and off["accounts"] == []


def test_a_server_without_tiktok_reads_as_not_available(job):
    fake = Fake()
    fake.fail["config"] = TikTokError("http_404", 404)
    assert make(job, fake).state()["enabled"] is False


def test_the_page_reaches_the_routes_with_its_token(job):
    server = serve.make_server(serve.App([], []), 0)
    app = server.RequestHandlerClass.app
    app.tiktok.api, app.tiktok.signed_in = Fake(), lambda: {"name": "me"}
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def ask(path, method="GET", token=True):
        request = urllib.request.Request(f"http://127.0.0.1:{app.port}{path}", method=method,
                                         headers={"X-SMTV-Token": app.token} if token else {})
        try:
            with urllib.request.urlopen(request, timeout=5) as r:
                return r.status, json.loads(r.read()), r.headers["Content-Security-Policy"]
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read()), ""

    try:
        status, state, csp = ask("/api/tiktok")
        assert status == 200 and state["accounts"][0]["id"] == "a1" and "tiktokcdn.com" in csp
        assert ask("/api/tiktok", token=False)[0] == 403
        assert ask("/api/tiktok/accounts/a1", "DELETE", token=False)[0] == 403 and app.tiktok.api.unlinked == []
        assert ask("/api/tiktok/accounts/a1", "DELETE")[0] == 200 and app.tiktok.api.unlinked == ["a1"]
        status, answer, _ = ask("/api/tiktok/nothing")
        assert status == 404 and answer["error"] == "not_found"
    finally:
        server.shutdown()
        server.server_close()


def test_state_maps_an_ended_sign_in_and_a_server_failure(job):
    fake = Fake()
    fake.fail["config"] = TikTokError("not_signed_in")
    assert make(job, fake).state()["signed_in"] is False
    fake.fail["config"] = TikTokError("unreachable", message="secret detail")
    with pytest.raises(Refused) as e:
        make(job, fake).state()
    assert (e.value.status, e.value.code, e.value.message) == (502, "unreachable", "unreachable")


def test_creator_info_gives_only_what_the_screen_shows(job):
    info = make(job, Fake()).route("POST", ["creator"], {"account": "a1"})
    assert info["creator_nickname"] == "Nick" and "extra" not in info
    assert SECRET not in json.dumps(info)


def test_tiktoks_own_code_wins_over_tiktok_failed(job):
    fake = Fake()
    fake.fail["token"] = TikTokError("tiktok_failed", 502, "spam_risk_too_many_posts")
    with pytest.raises(Refused) as e:
        make(job, fake).creator({"account": "a1"})
    assert e.value.code == "spam_risk_too_many_posts"


def test_not_audited_is_always_a_draft_whatever_the_page_asks(job):
    fake = Fake(audited=False)
    pub = make(job, fake)
    answer = send(pub)
    assert answer["mode"] == "draft"
    done = finished(pub, answer["task"])
    assert done["state"] == "done" and done["publish_id"] == "p-draft"
    assert fake.sent == [("draft", "c1.mp4", None)]
    row = recorded(pub, job, "SEND_TO_USER_INBOX")
    assert row["account"] == "a1" and row["display_name"] == "Nick" and row["mode"] == "draft" and row["at"]
    assert SECRET not in (job / "tiktok.json").read_text() + json.dumps(done)


def test_audited_posts_exactly_the_chosen_fields(job):
    fake = Fake(audited=True)
    fake.statuses = [{"status": "PUBLISH_COMPLETE"}]
    pub = make(job, fake)
    done = finished(pub, send(pub, post_info={**POST, "watermark": True})["task"])
    assert done["tiktok_status"] == "PUBLISH_COMPLETE" and done["progress"] == 1.0
    assert fake.sent == [("direct", "c1.mp4", POST)]


@pytest.mark.parametrize("change, code", [
    ({"privacy_level": ""}, "privacy_required"),
    ({"privacy_level": None}, "privacy_required"),
    ({"brand_content_toggle": True, "privacy_level": "SELF_ONLY"}, "branded_private"),
    ({"disable_duet": "no"}, "bad_request"),
    ({"title": "x" * 2201}, "bad_request"),
])
def test_a_direct_post_breaking_a_rule_is_refused(job, change, code):
    fake = Fake(audited=True)
    with pytest.raises(Refused) as e:
        send(make(job, fake), post_info={**POST, **change})
    assert e.value.code == code and fake.sent == []


@pytest.mark.parametrize("rel", ["../other.mp4", "clips/none.mp4", "notes.txt"])
def test_only_a_video_of_the_request_is_sent(job, rel):
    fake = Fake()
    with pytest.raises(Refused):
        send(make(job, fake), file=rel)
    assert fake.sent == []


def test_an_account_that_is_not_linked_is_refused(job):
    with pytest.raises(Refused) as e:
        send(make(job, Fake()), account="other")
    assert e.value.status == 404


def test_a_second_press_while_sending_is_the_same_upload(job):
    fake = Fake()
    fake.statuses = [{"status": "PROCESSING_UPLOAD"}]
    pub = make(job, fake)
    first = send(pub)["task"]
    assert send(pub)["task"] == first
    wait(lambda: fake.sent)
    assert len(fake.sent) == 1
    fake.statuses[:] = [{"status": "SEND_TO_USER_INBOX"}]
    finished(pub, first)


def test_a_failed_upload_says_why_and_is_noted_as_failed(job, capsys):
    fake = Fake()
    fake.fail["draft"] = TikTokError("spam_risk_too_many_pending_share", 403)
    pub = make(job, fake)
    done = finished(pub, send(pub)["task"])
    assert done["state"] == "failed" and done["error"] == "spam_risk_too_many_pending_share"
    row = recorded(pub, job, "failed")
    assert row["publish_id"] == "" and row["account"] == "a1"
    log = capsys.readouterr().err
    assert all(x in log for x in ("upload failed: spam_risk_too_many_pending_share", "clip=c1", "account=a1", "task="))
    assert SECRET not in log
    finished(pub, send(pub)["task"])       # a second failure is a second line, not over the first
    wait(lambda: len(json.loads((job / "tiktok.json").read_text())["c1"]) == 2)


def test_tiktok_refusing_the_video_is_recorded_as_failed(job):
    fake = Fake()
    fake.statuses = [{"status": "FAILED", "fail_reason": "duration_check_failed"}]
    pub = make(job, fake)
    done = finished(pub, send(pub)["task"])
    assert done["state"] == "failed" and done["error"] == "duration_check_failed"
    recorded(pub, job, "failed")


def test_no_answer_about_a_sent_clip_is_never_called_a_failure(job, monkeypatch):
    monkeypatch.setattr(tiktok_publish, "POLL_FOR_S", 0.05)
    fake = Fake()
    fake.fail["status"] = TikTokError("unreachable")
    pub = make(job, fake)
    done = finished(pub, send(pub)["task"])
    assert done["state"] == "done" and done["error"] == "status_unknown"
    recorded(pub, job, "unknown")


def test_link_signs_in_in_the_background(job):
    fake = Fake()
    pub = make(job, fake)
    pub.route("POST", ["link"], {})
    wait(lambda: pub.state()["link"]["state"] != "waiting")
    assert pub.state()["link"]["state"] == "done" and fake.linked == ["code"]
    fake.fail["login"] = TikTokError("login_timeout")
    pub.link()
    wait(lambda: pub.state()["link"]["state"] != "waiting")
    assert pub.state()["link"] == {"state": "failed", "error": "login_timeout", "url": ""}


def test_link_when_tiktok_is_off(job):
    with pytest.raises(Refused) as e:
        make(job, Fake(enabled=False)).link()
    assert e.value.code == "tiktok_disabled"


def test_a_new_link_cancels_the_waiting_one(job):
    """The real loopback: the first sign-in lets go of the return address at once."""
    from smtv_core import tiktok

    class Real(Fake):
        login = staticmethod(tiktok.login)

    pub = make(job, Real())
    pub.link()
    first = pub._link
    wait(lambda: first["url"] or first["state"] != "waiting")
    if first["state"] == "failed":
        pytest.skip("port 3455 is taken on this computer")
    assert "state=" in urllib.parse.urlsplit(first["url"]).query
    pub.link()
    assert first["state"] == "failed" and first["error"] == "cancelled" and not first["thread"].is_alive()
    wait(lambda: pub._link["url"])
    pub._cancel_link(pub._link)
    assert pub._link["state"] == "failed"


def test_unlink_and_unknown_routes(job):
    fake = Fake()
    pub = make(job, fake)
    pub.route("DELETE", ["accounts", "a1"], None)
    assert fake.unlinked == ["a1"]
    for method, parts in (("GET", ["nope"]), ("POST", ["accounts"]), ("GET", ["publish", "none"])):
        with pytest.raises(Refused) as e:
            pub.route(method, parts, {})
        assert e.value.status == 404


def test_a_cancel_between_the_check_and_the_address_still_reaches_the_sign_in(job):
    from smtv_core import tiktok

    class Real(Fake):
        login = staticmethod(tiktok.login)

    pub = make(job, Real())
    refused: list = []

    def cancel():
        try:
            pub._cancel_link(link)
        except Refused as e:
            refused.append(e.code)

    canceller = threading.Thread(target=cancel, daemon=True)

    class Racing(dict):
        def __getitem__(self, key):
            value = super().__getitem__(key)
            if key == "cancelled" and canceller.ident is None:       # the sign-in has just looked: cancel right now
                canceller.start()
                canceller.join(timeout=0.5)
            return value

    link = Racing(state="waiting", error="", url="", cancelled=False)
    login = threading.Thread(target=pub._login, args=(link, Real().config()), daemon=True)
    link["thread"] = login
    login.start()
    login.join(timeout=15)
    if link["error"] == "port_busy":
        pytest.skip("port 3455 is taken on this computer")
    canceller.join(timeout=10)
    assert not refused and not login.is_alive() and link["error"] == "cancelled"


def test_a_phone_cannot_link_or_unlink():
    assert phone.denied("POST", "/api/tiktok/link")
    assert phone.denied("DELETE", "/api/tiktok/accounts/a1")
    assert not phone.denied("GET", "/api/tiktok")
    assert not phone.denied("POST", "/api/tiktok/publish")


@pytest.mark.parametrize("damage", ["{not json", "[1]", '{"c1": 5}', "\udcff"])
def test_a_damaged_record_is_set_aside_never_written_over(job, damage, capsys):
    raw = damage.encode("utf-8", "surrogateescape")
    (job / "tiktok.json").write_bytes(raw)
    pub = make(job, Fake())
    finished(pub, send(pub)["task"])
    recorded(pub, job, "SEND_TO_USER_INBOX")
    assert (job / "tiktok.json.bad").read_bytes() == raw
    assert "damaged" in capsys.readouterr().err
    (job / "tiktok.json").write_bytes(b"again")
    assert pub.route("GET", ["jobs", "vodcut", "j"], None) == {"clips": {}}
    assert (job / "tiktok.json").read_bytes() == b"again" and len(list(job.glob("tiktok.json*.bad"))) == 1   # GET changes nothing
    finished(pub, send(pub)["task"])                     # written over only after it is set aside; the first one is kept too
    assert (job / "tiktok.json.bad").read_bytes() == raw and len(list(job.glob("tiktok.json*.bad"))) == 2


def test_a_record_that_cannot_be_read_is_left_alone_and_said(job, capsys):
    (job / "tiktok.json").mkdir()                        # there, and not readable as a file
    pub = make(job, Fake())
    done = finished(pub, send(pub)["task"])
    assert done["state"] == "done" and done["unrecorded"] is True
    assert (job / "tiktok.json").is_dir() and "not written" in capsys.readouterr().err
    with pytest.raises(Refused):
        pub.route("GET", ["jobs", "vodcut", "j"], None)


@pytest.mark.parametrize("break_it", ["_record", "_follow"])
def test_a_surprise_after_the_upload_never_leaves_it_processing(job, break_it, capsys):
    pub = make(job, Fake())

    def boom(*args):
        raise RuntimeError("surprise")

    setattr(pub, break_it, boom)
    done = finished(pub, send(pub)["task"])
    assert done["state"] == "done" and done["error"] == "status_unknown"
    assert "RuntimeError" in capsys.readouterr().err


class Counting(Fake):
    def __init__(self, expires_at=None):
        super().__init__()
        self.tokens = self.asked = 0
        self.expires_at = expires_at

    def token(self, account_id):
        self.tokens += 1
        return {"access_token": SECRET, **({"expires_at": self.expires_at} if self.expires_at else {})}

    def status(self, token, publish_id):
        self.asked += 1
        return super().status(token, publish_id)


@pytest.mark.parametrize("expires_at, tokens", [(None, 1), ("2999-01-01T00:00:00Z", 1), ("2000-01-01T00:00:00.000Z", 5)])
def test_the_token_is_kept_until_near_its_end(job, expires_at, tokens):
    fake = Counting(expires_at)
    fake.statuses = [{"status": "PROCESSING_UPLOAD"}] * 3 + [{"status": "SEND_TO_USER_INBOX"}]
    pub = make(job, fake)
    finished(pub, send(pub)["task"])
    assert fake.asked == 4 and fake.tokens == tokens       # one for the upload, then only past its end


@pytest.mark.parametrize("error, times", [
    (TikTokError("invalid_publish_id", 400), 3), (TikTokError("access_token_invalid", 401), 2),
    (TikTokError("reauth_required", 409), 1)])
def test_status_questions_stop_early_on_a_lasting_no_and_log_it_once(job, error, times, capsys):
    fake = Counting()
    fake.fail["status"] = error
    pub = make(job, fake)
    done = finished(pub, send(pub)["task"])
    assert done["error"] == "status_unknown" and fake.asked == times
    assert capsys.readouterr().err.count(f"status: {error.code}") == 1


def test_a_rate_limit_is_waited_out(job):
    class Slow(Counting):
        def status(self, token, publish_id):
            self.asked += 1
            if self.asked < 6:
                raise TikTokError("rate_limit_exceeded", 429)
            return {"status": "SEND_TO_USER_INBOX"}

    pub = make(job, Slow())
    assert finished(pub, send(pub)["task"])["error"] == ""


def test_old_finished_uploads_are_forgotten(job, monkeypatch):
    pub = make(job, Fake())
    task = send(pub)["task"]
    finished(pub, task)
    wait(lambda: pub._tasks[task]["ended"] is not None)
    monkeypatch.setattr(tiktok_publish, "KEEP_TASKS_S", -1)
    with pytest.raises(Refused):
        pub.task(task)


def test_only_a_taken_address_is_called_a_busy_port(job, capsys):
    fake = Fake()
    pub = make(job, fake)
    for step, error in (("login", "port_busy"), ("link", "internal")):
        fake.fail = {step: OSError("x")}

        def link(*args, fake=fake):
            fake._maybe("link")

        fake.link = link
        pub.link()
        wait(lambda: pub.state()["link"]["state"] != "waiting")
        assert pub.state()["link"]["error"] == error
    assert "link: OSError" in capsys.readouterr().err


def test_an_earlier_sign_in_that_will_not_let_go_is_said(job):
    class Stuck:
        def join(self, timeout):
            pass

        def is_alive(self):
            return True

    pub = make(job, Fake())
    pub._link = {"state": "waiting", "error": "", "url": "", "cancelled": False, "thread": Stuck()}
    with pytest.raises(Refused) as e:
        pub.link()
    assert e.value.code == "port_busy"


def test_a_surprise_is_logged_with_the_action_and_the_account(job, capsys):
    fake = Fake()
    fake.fail["creator_info"] = KeyError("x")
    with pytest.raises(Refused):
        make(job, fake).creator({"account": "a1"})
    assert "creator account=a1: KeyError" in capsys.readouterr().err


@pytest.mark.parametrize("answer", [None, [], "no", 5])
def test_a_status_answer_of_another_shape_still_ends_the_record(job, monkeypatch, answer):
    monkeypatch.setattr(tiktok_publish, "POLL_FOR_S", 0.05)
    fake = Fake()
    fake.statuses = [answer]
    pub = make(job, fake)
    done = finished(pub, send(pub)["task"])
    assert done["state"] == "done" and done["error"] == "status_unknown"
    recorded(pub, job, "unknown")


def test_a_surprise_while_following_still_ends_the_record(job):
    pub = make(job, Fake())

    def boom(*args):
        raise RuntimeError("surprise")

    pub._follow = boom
    finished(pub, send(pub)["task"])
    recorded(pub, job, "unknown")


def test_a_cancel_after_the_return_leaves_the_sign_in_to_finish(job):
    release = threading.Event()

    class Slow(Fake):
        def link(self, code, verifier, redirect_uri):
            release.wait(10)
            super().link(code, verifier, redirect_uri)

    fake = Slow()
    pub = make(job, fake)
    pub.link()
    first = pub._link
    wait(lambda: first["state"] == "finishing")
    assert pub.state()["link"] == {"state": "waiting", "error": "", "url": ""}
    pub._cancel_link(first)                       # returns at once, no «port_busy»
    assert not first["cancelled"] and first["thread"].is_alive()
    release.set()
    first["thread"].join(5)
    assert first["state"] == "done" and fake.linked == ["code"]


@pytest.mark.parametrize("signed_in, docker, shown", [(True, False, True), (False, False, False), (True, True, False)])
def test_whether_to_offer_publishing_never_asks_the_server(job, signed_in, docker, shown):
    fake = Fake()
    fake.fail["config"] = AssertionError("asked")
    pub = make(job, fake, signed_in=signed_in)
    pub.in_docker = lambda: docker
    assert pub.route("GET", ["here"], None) == {"publish": shown}


def test_a_clip_name_with_a_newline_is_refused(job):
    with pytest.raises(Refused) as e:
        send(make(job, Fake()), clip="c1\n")
    assert e.value.code == "bad_request"
