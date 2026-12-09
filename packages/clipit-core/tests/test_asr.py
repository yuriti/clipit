import json
from pathlib import Path

import pytest

from clipit_core import prompts
from clipit_core.asr import engines, language, words


def test_plan_windows_covers_the_range_with_padding():
    ws = words.plan_windows(0, 50, grid=18, pad=3)
    assert [(w["grid_start"], w["grid_end"]) for w in ws] == [(0, 18), (18, 36), (36, 50)]
    assert ws[1]["start"] == 15 and ws[1]["end"] == 39 and ws[0]["start"] == 0 and ws[-1]["end"] == 50


def test_gigaam_tokens_to_words():
    out = words.words_space_tokens([" при", "вет", " ", "мир"], [0.0, 0.04, 0.3, 0.5], None, offset=10, frame_s=0.04)
    assert [w["word"] for w in out] == [" привет", " мир"]
    assert out[0]["start"] == 10.0 and out[0]["end"] <= out[1]["start"]


def test_parakeet_marker_tokens_to_words():
    out = words.words_marker_tokens(["▁hel", "lo", "▁wor", "ld", " again"], [0.0, 0.08, 0.4, 0.48, 0.9], None, offset=0, frame_s=0.08)
    assert [w["word"] for w in out] == [" hello", " world", " again"]


def test_stitch_keeps_each_word_once_at_the_seam():
    ws = words.plan_windows(0, 36, grid=18, pad=3)
    w = lambda text, t: {"word": " " + text, "start": t, "end": t + 0.3, "probability": 1.0}  # noqa: E731
    first = [w("a", 1.0), w("b", 17.5), w("c", 18.2)]          # c is past the grid line: belongs to the second window
    second = [w("b", 17.5), w("c", 18.2), w("d", 30.0)]        # b starts before the line: belongs to the first
    assert [x["word"].strip() for x in words.stitch_windows(ws, [first, second])] == ["a", "b", "c", "d"]


def test_segments_close_at_sentence_end_and_pause():
    w = lambda text, t: {"word": " " + text, "start": t, "end": t + 0.4, "probability": 1.0}  # noqa: E731
    seq = [w("one", 0), w("two", 1), w("three", 2), w("four", 3), w("five.", 4.2), w("after", 4.7), w("pause", 8.0)]
    segs = words.with_ids(words.segments(seq))
    assert [s["text"] for s in segs] == ["one two three four five.", "after", "pause"]
    assert [s["sid"] for s in segs] == ["s00000", "s00001", "s00002"]


def test_filtered_segments_drop_loops():
    seg = lambda text: {"text": text, "start": 0, "end": 1, "words": []}  # noqa: E731
    loop = "subtitles by the community"
    out = words.filtered_segments([seg("hello there"), seg(loop), seg(loop), seg("ok"), seg(loop), seg(" ")])
    assert [s["text"] for s in out] == ["hello there", "ok"]


def test_language_guess_and_engine_choice():
    assert language.guess("Короче, вчера после стрима заказал пиццу, приложение пишет, что курьер у подъезда") == "ru"
    assert language.guess("Вчора після стріму замовив піцу, і кур'єр сказав, що він біля їхнього під'їзду") == "uk"
    assert language.guess("so yesterday I ordered a pizza after stream and the courier was outside my door") == "latin"
    assert language.guess("ok ok") is None
    assert engines.engine_for("ru") is engines.GIGAAM
    assert engines.engine_for("uk") is engines.PARAKEET and engines.engine_for("latin") is engines.PARAKEET
    with pytest.raises(ValueError):
        engines.engine_for("ja")


def test_bundled_prompts_are_english_and_have_schemas():
    for name in ("vod/pass1-prompt.txt", "vod/pass2-prompt.txt", "vod/recap-prompt.txt", "fit/prompt-policy.txt"):
        assert not any("Ѐ" <= c <= "ӿ" for c in prompts.text(name)), name
    for name in ("pass1", "pass2", "fit", "recap", "critic", "layout", "banner"):
        assert prompts.schema(name)["type"] == "object"
    assert prompts.version() == "1.2.0"


# --- the language without listening, and models that download on first use -----------------------------------

def test_auto_language_takes_the_recordings_own_else_it_is_listened_to(tmp_path):
    from clipit_core.asr.language import choose
    assert choose("en", tmp_path) == "en" and choose("ru-RU", tmp_path) == "ru" and choose("de_DE", tmp_path) == "de"
    # stage 15: no hint is never «Russian» unheard, with or without Parakeet on this computer
    assert choose(None, tmp_path) is None and choose("", tmp_path) is None and choose("xx", tmp_path) is None


def test_gigaam_tells_another_language_by_its_latin_letters():
    from clipit_core.asr import language

    english = "fall and agan a anken the frown the kavestadafutipto sniperona good position avrili lusty for eir blaking"
    russian = "я не знаю клининг не могу заказать никак так так робот пылесос я думаю отдать кому то"
    assert language.guess(english) == "latin" and language.guess(russian) == "ru" and language.guess("ну") is None


def test_a_missing_model_downloads_with_progress_and_says_so(tmp_path, monkeypatch):
    from clipit_core.asr import engines
    seen = []

    def fake_load(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        (self.dir / "big.bin").write_bytes(b"x" * (3 * 1024 * 1024))
        (self.dir / "encoder-model.onnx").write_bytes(b"x")
        import time
        time.sleep(0.15)
        return self

    monkeypatch.setattr(engines.Recognizer, "load", fake_load)
    engines.load_watched(engines.PARAKEET, lambda mb, total: seen.append((mb, total)), tmp_path, every_s=0.05)
    assert seen[-1] == (2432, 2432) and any(mb == 3 for mb, _ in seen[:-1])
    seen.clear()
    engines.load_watched(engines.PARAKEET, lambda mb, total: seen.append(mb), tmp_path)        # here now: no download, no progress
    assert seen == []


def test_a_model_downloads_on_first_use_even_when_its_folder_is_there_empty(tmp_path, monkeypatch):
    import sys
    import types

    from clipit_core.asr import engines
    seen = {}

    class Model:
        def with_timestamps(self):
            return self

    def load_model(name, path, providers=None):
        seen["existed"] = Path(path).exists()           # onnx-asr downloads only into a folder that is not there yet
        return Model()

    monkeypatch.setitem(sys.modules, "onnx_asr", types.SimpleNamespace(load_model=load_model))
    (tmp_path / "gigaam").mkdir()
    (tmp_path / "gigaam" / "config.json").write_text("{}", encoding="utf-8")       # left by an interrupted download, no model in it
    engines.Recognizer(engines.GIGAAM, tmp_path).load()
    assert seen["existed"] is False
    (tmp_path / "gigaam").mkdir()
    (tmp_path / "gigaam" / "v3_e2e_rnnt_encoder.onnx").write_bytes(b"x")
    engines.Recognizer(engines.GIGAAM, tmp_path).load()
    assert seen["existed"] is True and (tmp_path / "gigaam" / "v3_e2e_rnnt_encoder.onnx").exists()   # a model on disk stays


HOLD = """import sys, time
from pathlib import Path
from clipit_core.asr.engines import download_lock
with download_lock(Path(sys.argv[1])):
    print("held", flush=True)
    time.sleep(60)
"""


@pytest.mark.parametrize("which", ["gigaam", "whisper"])
def test_a_folder_another_process_downloads_into_is_left_alone_until_it_is_gone(tmp_path, monkeypatch, which):
    import subprocess
    import sys
    import threading
    import time
    import types

    from clipit_core.asr import whisper

    class Model:
        def with_timestamps(self):
            return self

    fetched = []
    monkeypatch.setitem(sys.modules, "onnx_asr", types.SimpleNamespace(load_model=lambda *a, **k: (fetched.append(1), Model())[1]))
    utils = types.SimpleNamespace(download_model=lambda repo, output_dir: fetched.append(1))
    monkeypatch.setitem(sys.modules, "faster_whisper", types.SimpleNamespace(utils=utils))
    monkeypatch.setitem(sys.modules, "faster_whisper.utils", utils)
    folder = tmp_path / which
    folder.mkdir()
    (folder / "part.bin").write_bytes(b"half")
    engines.downloading_mark(folder).write_text("", encoding="utf-8")
    other = subprocess.Popen([sys.executable, "-c", HOLD, str(folder)], stdout=subprocess.PIPE, text=True)
    try:
        assert other.stdout.readline().strip() == "held"
        work = (lambda: engines.Recognizer(engines.GIGAAM, tmp_path).load()) if which == "gigaam" else (lambda: whisper.download(tmp_path))
        thread = threading.Thread(target=work, daemon=True)
        thread.start()
        time.sleep(0.5)
        assert thread.is_alive() and not fetched and (folder / "part.bin").read_bytes() == b"half"
    finally:
        other.kill()                       # a crashed process: the system frees its lock
        other.wait(timeout=10)
    thread.join(10)
    assert not thread.is_alive() and fetched == [1]


@pytest.mark.parametrize("damaged", [5, "x", [1]])
def test_a_damaged_note_of_a_failure_is_written_over(monkeypatch, tmp_path, damaged):
    from clipit_core.asr import failures
    monkeypatch.setenv("CLIPIT_HOME", str(tmp_path))
    state = tmp_path / "run" / "speech-download.json"
    state.parent.mkdir()
    state.write_text(json.dumps({"whisper": damaged}), encoding="utf-8")
    failures.record("whisper", "no network")
    assert failures.get("whisper")["count"] == 1 and failures.get("whisper")["reason"] == "no network"


def test_failures_noted_at_the_same_time_are_all_counted(monkeypatch, tmp_path):
    import threading
    import time

    from clipit_core.asr import failures
    monkeypatch.setenv("CLIPIT_HOME", str(tmp_path))
    load = failures._load

    def slow():
        data = load()
        time.sleep(0.02)
        return data
    monkeypatch.setattr(failures, "_load", slow)
    threads = [threading.Thread(target=failures.record, args=("whisper", "x")) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(20)
    assert failures.count("whisper") == 8
    assert sorted(p.name for p in (tmp_path / "run").iterdir()) == ["speech-download.json", "speech-download.lock"]


def test_only_the_part_being_installed_is_measured(monkeypatch, tmp_path):
    from clipit_core import parts
    from clipit_core.asr import catalog
    monkeypatch.setenv("CLIPIT_HOME", str(tmp_path))
    spec = {"wheels": [{"url": "u", "size": 1, "sha256": "x"}]}
    monkeypatch.setattr(parts, "manifest", lambda name, app=None: spec)
    for folder in (parts.folder(parts.WHISPER, spec), tmp_path / "parts" / ".whisper-abc",
                   tmp_path / "parts" / "whisper-000000000000", tmp_path / "parts" / "other"):
        folder.mkdir(parents=True)
        (folder / "f").write_bytes(bytes(3_000_000))
    one = catalog.folder_mb(parts.folder(parts.WHISPER, spec))
    assert one > 0 and catalog.package_on_disk_mb(catalog.WHISPER_M) == 2 * one


@pytest.mark.parametrize("said, code", [
    ("requests.exceptions.ConnectionError: HTTPSConnectionPool(host='x'): Max retries exceeded", "network"),
    ("OSError: [Errno 28] No space left on device", "disk_full"),
    ("clipit_core.filelock.LockTimeout: the download into whisper is held by another ClipIt process", "lock_wait"),
    ("ValueError: a surprise", None)])
def test_a_known_cause_is_kept_in_plain_words_and_the_rest_goes_to_the_log(monkeypatch, tmp_path, said, code):
    from clipit_core.asr import failures
    monkeypatch.setenv("CLIPIT_HOME", str(tmp_path))
    failures.record("whisper", said, "Traceback (most recent call last):\n  boom")
    assert failures.get("whisper")["reason"] == (failures.PLAIN[code] if code else said)
    log = failures.log_file().read_text(encoding="utf-8")
    assert said in log and "Traceback" in log
