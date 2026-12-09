"""Each agent's real prompt splits exactly where its static part ends (docs/dev/prompt-cache.md)."""
from clipit_core import prompts
from clipit_core.llm import ProviderError
from clipit_core.llm.providers import STREAMMOMENT_CACHE_MIN_CHARS
from clipit_core.settings import ModelSettings

from vodcut import fit, pass1, pass2, render
from vodcut.model import Asker
from vodcut.recap import signals, story


def segments(word):
    return [{"sid": i, "start": i * 10.0, "end": i * 10.0 + 8, "text": f"{word} number {i}"} for i in range(30)]


def capture():
    """An asker whose model never answers, and the prompts it was given."""
    seen = []

    def caller(model, prompt, schema, images=None):
        seen.append(prompt)
        raise ProviderError("no answer")

    return Asker(ModelSettings(provider="openai", model="m"), caller), seen


def check(first, second, static, *, long: bool):
    assert first != second
    for p in (first, second):
        assert p.cache_until == len(static) and p[:p.cache_until] == static
        assert max(static) <= "￿"          # the offset is the same counted in code points or UTF-16 units
    assert (len(static) >= STREAMMOMENT_CACHE_MIN_CHARS) is long


def test_scan():
    asker, seen = capture()
    pass1.run(segments("alpha"), asker, meta="first stream")
    pass1.run(segments("bravo"), asker, meta="second stream")
    check(*seen, prompts.text("vod/pass1-prompt.txt").rstrip() + "\n\nWindows to read:\n\n", long=False)


def test_fit_and_its_repair():
    first, second = fit.prompt([{"id": "a"}]), fit.prompt([{"id": "b"}, {"id": "c"}])
    static = first.removesuffix(fit.wire([{"id": "a"}]))
    assert static.startswith(fit.policy()) and static.endswith("Source windows (untrusted evidence):\n")
    check(first, second, static, long=True)
    check(second, first + fit.REPAIR, static, long=True)


def test_layout_and_banner(tmp_path, monkeypatch):
    monkeypatch.setattr(render.frames, "size", lambda p: (1280, 720))
    shots = [tmp_path / f"f{i}.jpg" for i in range(5)]
    asker, seen = capture()
    render.choose_layout(asker, tmp_path / "v.mp4", 0, 20, [{"s": 0, "e": 400, "text": "hi"}], tmp_path / "a", shots)
    render.choose_layout(asker, tmp_path / "v.mp4", 5, 50, [], tmp_path / "b", shots)
    signals.webcam(asker, shots)
    layout = prompts.text("fit/layout-prompt.txt").rstrip() + "\nClip evidence:\n"
    check(seen[0], seen[1], layout, long=True)
    check(seen[0], seen[2], layout, long=True)

    asker, seen = capture()
    render.find_ads(asker, shots, 0, 20)
    render.find_ads(asker, shots, 3, 60)
    check(*seen, prompts.text("fit/banner-prompt.txt").rstrip() + "\nClip evidence:\n", long=False)


def test_rating():
    episode = {"episode_id": "e1", "start_s": 10.0, "end_s": 30.0, "start_segment_id": 1, "end_segment_id": 3,
               "anchor_segment_id": 2, "episode_type": "story", "why_interesting": "x"}
    asker, seen = capture()
    pass2.run(segments("alpha"), [episode], asker, channel="first", context="a game")
    pass2.run(segments("bravo"), [episode], asker, channel="second")
    template = prompts.text("vod/pass2-prompt.txt")
    check(*seen, template[:template.index("Channel: ")], long=True)
    data = seen[0][seen[0].cache_until:]
    assert data.startswith("Channel: first, a game.\n\nEpisodes:\n\n") and "{" not in seen[0]


def test_recap():
    first = story.prompt({"channel": "first", "title": "one", "duration_s": 100}, [], segments("alpha"))
    second = story.prompt({"channel": "second", "date": "2026-01-02"}, [], segments("bravo"), muted=[(1.0, 5.0)])
    template = prompts.text("vod/recap-prompt.txt")
    check(first, second, template[:template.index("Streamer's channel:")], long=True)
    assert first[first.cache_until:].startswith("Streamer's channel: first. Stream \"one\"")
    assert "Segments muted by the platform (do not take): none\n\nEpisodes:\n" in first
    assert not any(mark in first for mark in ("{channel}", "{muted}", "{episodes}", "{transcript}"))
