"""Speech model downloads that failed: kept on disk, so the check of this computer still says why after ClipIt restarts,
and the download at the first launch stops trying after a few in a row. Each failure also goes to
`<ClipIt home>/logs/speech.log`, which a problem report carries. Writing never raises: it is a note about a failure.
"""
from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path

from .. import paths
from ..filelock import ProcessLock

LOG_KEEP_BYTES = 200_000

# The causes people can act on, in plain words: the window knows these beginnings and translates them (`SPEECH_WHY` in
# app.js). What the download itself said goes to the log only.
PLAIN = {
    "lock_wait": "another download of this model did not end in time: wait for it or restart the computer, then try again",
    "disk_full": "not enough room on the disk: free some space and try again",
    "network": "the network is not responding: check the internet connection and try again",
}
_SIGNS = {
    "lock_wait": ("locktimeout", "is held by another"),
    "disk_full": ("no space left", "errno 28", "winerror 112", "not enough space on the disk", "not enough room",
                  "disk quota"),
    "network": ("network is not responding", "network is unreachable", "no route to host", "connectionerror",
                "connection refused", "connection reset", "connection aborted", "connecttimeout", "readtimeout",
                "timeouterror", "timed out", "urlerror", "getaddrinfo", "name or service not known",
                "nodename nor servname", "name resolution", "max retries", "sslerror", "localentrynotfounderror"),
}


def plain(reason: str) -> str:
    """The reason in plain words when its cause is a known one, else as it came."""
    low = reason.lower()
    return next((PLAIN[code] for code, signs in _SIGNS.items() if any(s in low for s in signs)), reason)


def _state_file() -> Path:
    return paths.home() / "run" / "speech-download.json"


# one load-change-save at a time: the window's threads and its downloads, other ClipIt processes
_LOCK = ProcessLock(lambda: _state_file().with_name("speech-download.lock"), "the note of failed speech downloads", 10.0)


def log_file() -> Path:
    return paths.home() / "logs" / "speech.log"


def _load() -> dict:
    try:
        data = json.loads(_state_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _save(data: dict) -> None:
    f = _state_file()
    f.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f.name + ".", dir=f.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            out.write(json.dumps(data, ensure_ascii=False))
        os.replace(name, f)
    finally:
        Path(name).unlink(missing_ok=True)       # still there only when writing it failed


def get(model_id: str) -> dict | None:
    """{"count": failures in a row, "reason": the last one, "at": when} to show, or None. A download that could not
    even start since then is shown instead, with "not_started": True."""
    found = _load().get(model_id)
    if not isinstance(found, dict):
        return None
    if found.get("not_started"):
        return {"count": _count(found), "reason": found["not_started"], "at": found.get("at"), "not_started": True}
    return found if found.get("reason") else None


def count(model_id: str) -> int:
    """Failures in a row, whether the last one is still shown or not."""
    return _count(_load().get(model_id))


def _count(entry: object) -> int:
    try:
        return int(entry.get("count", 0)) if isinstance(entry, dict) else 0
    except (ValueError, TypeError):
        return 0


def hide(model_id: str) -> None:
    """A new download starts: the old reason is not shown any more, the count of failures in a row stays."""
    try:
        with _LOCK:
            data = _load()
            entry = data.get(model_id)
            if isinstance(entry, dict):
                shown = [entry.pop(k, None) for k in ("reason", "not_started")]
                if any(v is not None for v in shown):
                    _save(data)
    except OSError as e:
        print(f"speech download {model_id}: the old failure could not be cleared: {e}")


def record(model_id: str, reason: str, tail: str = "") -> None:
    reason = reason[:300]
    try:
        with _LOCK:
            data = _load()
            entry = data.get(model_id)
            count = int(entry.get("count", 0) if isinstance(entry, dict) else 0) + 1
            data[model_id] = {"count": count, "reason": plain(reason), "at": time.time()}
            _save(data)
    except (OSError, ValueError, TypeError) as e:
        print(f"speech download {model_id}: the failure could not be saved: {e}")
    _log(model_id, reason, tail)
    print(f"speech download {model_id} failed: {reason}")


def not_started(model_id: str, reason: str) -> None:
    """Why a download did not even begin (no room on the disk): shown, but not a failed try."""
    reason = reason[:300]
    try:
        with _LOCK:
            data = _load()
            entry = data.get(model_id)
            data[model_id] = {**(entry if isinstance(entry, dict) else {}), "not_started": plain(reason), "at": time.time()}
            _save(data)
    except OSError as e:
        print(f"speech download {model_id}: why it did not start could not be saved: {e}")
    _log(model_id, f"not started: {reason}")
    print(f"speech download {model_id} not started: {reason}")


def _log(model_id: str, reason: str, tail: str = "") -> None:
    try:
        log = log_file()
        log.parent.mkdir(parents=True, exist_ok=True)
        if log.is_file() and log.stat().st_size > LOG_KEEP_BYTES:
            log.replace(log.with_suffix(".log.1"))
        with log.open("a", encoding="utf-8") as out:
            out.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {model_id}: {reason}\n")
            out.writelines(f"    {line}\n" for line in tail.splitlines()[-20:])
    except OSError as e:
        print(f"speech download {model_id}: the failure could not be logged: {e}")


def clear(model_id: str) -> None:
    try:
        with _LOCK:
            data = _load()
            if data.pop(model_id, None) is not None:
                _save(data)
    except OSError as e:
        print(f"speech download {model_id}: the old failure could not be cleared: {e}")
