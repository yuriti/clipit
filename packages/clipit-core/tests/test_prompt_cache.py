"""The static start of a prompt is marked where the prompt is built and told to the StreamMoment server."""
from clipit_core import account, critic
from clipit_core.llm import providers
from clipit_core.llm.prompt import Prompt
from clipit_core.settings import ModelSettings


def test_appending_keeps_the_mark_and_other_changes_drop_it():
    p = Prompt("static|", "data")
    p += " again"
    assert p == "static|data again" and p.cache_until == 7
    assert (p + "!").cache_until == 7
    assert not hasattr("before " + p, "cache_until") and not hasattr(p.replace("static", "x"), "cache_until")


def _body(monkeypatch, prompt) -> dict:
    sent = {}

    def authorized(method, path, body, headers, timeout):
        sent.update(body)
        return 200, {"data": {}}

    monkeypatch.setattr(account, "authorized", authorized)
    providers.call_streammoment(ModelSettings(provider="streammoment", agent="fit"), prompt, {"type": "object"}, [])
    return sent


def test_the_server_is_told_only_about_a_long_enough_static_start(monkeypatch):
    long = providers.STREAMMOMENT_CACHE_MIN_CHARS
    body = _body(monkeypatch, Prompt("s" * long, "data"))
    assert body["prompt_cache_until"] == long and body["prompt"] == "s" * long + "data"
    assert "prompt_cache_until" not in _body(monkeypatch, Prompt("s" * (long - 1), "data"))
    assert "prompt_cache_until" not in _body(monkeypatch, "s" * (long + 1))


def test_critic_alone_and_in_a_group_share_the_same_static_start(tmp_path, monkeypatch):
    monkeypatch.setattr(critic.stills, "extract", lambda video, times, out, **kw: [tmp_path / f"{i}.jpg" for i in range(len(times))])
    asked = []

    def ask(prompt, schema, images, purpose):
        asked.append(prompt)
        return None, {"error": "x"}

    for peak_lines in (False, True):
        asked.clear()
        one = {"duration_s": 20.0, "title": "first", "channel": "a"}
        two = {"duration_s": 41.0, "title": "second", "channel": "b"}
        critic.look(ask, tmp_path / "v.mp4", one, tmp_path / "w1", peak_lines=peak_lines)
        critic.look(ask, tmp_path / "v.mp4", two, tmp_path / "w2", peak_lines=peak_lines, revision={"fix": "drop_hook"})
        critic.look_together(ask, [(tmp_path / "v.mp4", f, tmp_path / f"g{i}", None) for i, f in enumerate((one, two))], peak_lines=peak_lines)
        static = critic.policy(peak_lines) + "\n\n"
        assert len(asked) == 3 and len(static) >= providers.STREAMMOMENT_CACHE_MIN_CHARS
        assert [p[:p.cache_until] for p in asked] == [static] * 3
        assert [p[p.cache_until:].split()[0] for p in asked] == ["Video", "Video", "Below"]
