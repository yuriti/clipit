"""Speech model downloads that failed: kept on disk, so the check of this computer still says why after SMTV restarts,
and the download at the first launch stops trying after a few in a row. Each failure also goes to
`<SMTV home>/logs/speech.log`, which a problem report carries. Writing never raises: it is a note about a failure.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from .. import paths

LOG_KEEP_BYTES = 200_000


def _state_file() -> Path:
    return paths.home() / "run" / "speech-download.json"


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
    tmp = f.with_name(f"{f.name}.{os.getpid()}")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(f)


def get(model_id: str) -> dict | None:
    """{"count": failures in a row, "reason": the last one, "at": when} to show, or None."""
    found = _load().get(model_id)
    return found if isinstance(found, dict) and found.get("reason") else None


def count(model_id: str) -> int:
    """Failures in a row, whether the last one is still shown or not."""
    found = _load().get(model_id)
    try:
        return int(found.get("count", 0)) if isinstance(found, dict) else 0
    except (ValueError, TypeError):
        return 0


def hide(model_id: str) -> None:
    """A new download starts: the old reason is not shown any more, the count of failures in a row stays."""
    try:
        data = _load()
        entry = data.get(model_id)
        if isinstance(entry, dict) and entry.pop("reason", None) is not None:
            _save(data)
    except OSError as e:
        print(f"speech download {model_id}: the old failure could not be cleared: {e}")


def record(model_id: str, reason: str, tail: str = "") -> None:
    reason = reason[:300]
    try:
        data = _load()
        entry = data.get(model_id)
        count = int(entry.get("count", 0) if isinstance(entry, dict) else 0) + 1
        data[model_id] = {"count": count, "reason": reason, "at": time.time()}
        _save(data)
    except (OSError, ValueError, TypeError) as e:
        print(f"speech download {model_id}: the failure could not be saved: {e}")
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
    print(f"speech download {model_id} failed: {reason}")


def clear(model_id: str) -> None:
    try:
        data = _load()
        if data.pop(model_id, None) is not None:
            _save(data)
    except OSError as e:
        print(f"speech download {model_id}: the old failure could not be cleared: {e}")
