"""What ClipIt keeps from its old name, SMTV, so that nothing a person has stops working after the rename.

Everything that mentions the old name lives here, in one place, and is meant to be deleted together once nobody runs
0.2.x any more:

- environment variables: `SMTV_X` is still read when `CLIPIT_X` is not set (`adopt_env`, called when `clipit_core` is
  imported, so every program of the package, jobs and tools included, sees the new names only);
- entry point groups: tools and subscribers of 0.2.x were declared under `smtv.tools` / `smtv.subscribers`
  (`entry_points`);
- the data folders and the system keychain service (`migrate_folders`, `LEGACY_KEYRING_SERVICE`, used by `paths` and
  `settings`);
- the settings section `tools.smtv` (`migrate_tools_section`).

Nothing here deletes a person's data: a folder is moved (or copied, when it cannot be moved), a key is deleted from the
old keychain entry only after the new entry was written and read back.
"""
from __future__ import annotations

import os
import shutil
import sys
import time
from importlib import metadata
from pathlib import Path

OLD = "smtv"
NEW = "clipit"
LEGACY_KEYRING_SERVICE = OLD
LOG_NAME = "migration.log"


def adopt_env(environ: dict | None = None) -> list[str]:
    """For every SMTV_X that is set while CLIPIT_X is not, sets CLIPIT_X to its value. The new name always wins.
    Returns the names that were taken over (for a test; never the values: some are keys)."""
    env = os.environ if environ is None else environ
    taken = []
    for name in [n for n in env if n.startswith("SMTV_")]:
        new = "CLIPIT_" + name[len("SMTV_"):]
        if new not in env:
            env[new] = env[name]
            taken.append(name)
    return taken


def entry_points(group: str) -> list:
    """The entry points of `group` (clipit.tools, clipit.subscribers) and of the same group under the old name
    (smtv.tools: tools built for 0.2.x), the new ones first; a name found under both is taken from the new group only."""
    found, seen = [], set()
    for g in (group, OLD + group[len(NEW):] if group.startswith(NEW + ".") else group):
        for ep in metadata.entry_points(group=g):
            if ep.name not in seen:
                seen.add(ep.name)
                found.append(ep)
    return found


def _log(new: Path, text: str) -> None:
    """One line to the migration log inside the new folder (when there is one) and to stderr."""
    print(f"clipit: {text}", file=sys.stderr)
    try:
        logs = new / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        with open(logs / LOG_NAME, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {text}\n")
    except OSError:
        pass


def move_folder(old: Path, new: Path) -> str:
    """The old folder of SMTV becomes ClipIt's, once. Returns what happened: 'none' (no old folder), 'both' (both exist:
    the new one is kept, the old one is left untouched), 'moved', 'copied' (it could not be renamed: the old one stays
    as it is) or 'failed' (nothing was changed; ClipIt starts empty and the log says why)."""
    if not old.is_dir():
        return "none"
    if new.exists():
        marker = new / "logs" / LOG_NAME
        if not marker.exists():        # said once; every start would only repeat it
            _log(new, f"both {old} and {new} exist: ClipIt uses {new}; {old} was left untouched")
        return "both"
    try:
        old.rename(new)
        _log(new, f"moved {old} to {new}")
        return "moved"
    except OSError as e:
        rename_error = f"{type(e).__name__}: {e}"
    partial = new.with_name(new.name + ".migrating")
    try:
        shutil.rmtree(partial, ignore_errors=True)     # our own leftover of an interrupted copy, never a person's data
        shutil.copytree(old, partial, symlinks=True)
        partial.rename(new)
    except OSError as e:
        shutil.rmtree(partial, ignore_errors=True)
        print(f"clipit: could not move {old} to {new} ({rename_error}) or copy it ({type(e).__name__}: {e}); "
              f"{old} is untouched", file=sys.stderr)
        return "failed"
    _log(new, f"copied {old} to {new} (it could not be renamed: {rename_error}); {old} was left untouched")
    return "copied"


def migrate_folders(platform: str | None = None, home: Path | None = None, environ: dict | None = None) -> dict[str, str]:
    """Moves SMTV's data folder and, on Windows, the folder of its key file to ClipIt's names. Returns {old folder: what happened}."""
    platform = platform or sys.platform
    env = os.environ if environ is None else environ
    home = home or Path.home()
    if platform == "win32":
        bases = [Path(env.get("APPDATA") or home / "AppData" / "Roaming"),
                 Path(env.get("LOCALAPPDATA") or home / "AppData" / "Local")]     # the data; the key file (paths.secrets_key_file)
    elif platform == "darwin":
        bases = [home / "Library" / "Application Support"]
    else:
        bases = [Path(env.get("XDG_DATA_HOME") or home / ".local" / "share")]
    return {str(base / OLD): move_folder(base / OLD, base / NEW) for base in bases}


def migrate_tools_section(tools: dict) -> bool:
    """Settings `tools`: the section `smtv` (the program's own settings) becomes `clipit`; a key in both stays as in the
    new one. Returns True when the dictionary changed."""
    old = tools.get(OLD)
    if not isinstance(old, dict):
        return False
    new = tools.get(NEW)
    tools[NEW] = {**old, **new} if isinstance(new, dict) else old
    del tools[OLD]
    return True
