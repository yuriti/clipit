"""`clipit shortcut`: the ClipIt icon, so ClipIt starts like any other program, without a terminal.

What it makes, for the person who is signed in (no administrator rights anywhere):
- macOS: `~/Applications/ClipIt.app`, whose script hands over to `clipit app` (ClipIt's own window, `window.py`): the process
  is ClipIt.app's, with its name and icon in the Dock, and a second click brings the running window forward.
- Windows: `ClipIt.lnk` on the desktop and in the Start menu, running `pythonw` (no console window), with the
  taskbar id (`APP_ID`, `winlink.py`). The desktop apps make no shortcut (`own_shortcut`).
- Linux: `clipit.desktop` in the applications menu and on the desktop.

Everything that touches the system goes through `System` (files under `home`, helper commands), so the tests check what
would be written without writing it.
"""
from __future__ import annotations

import os
import plistlib
import shlex
import shutil
import struct
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from clipit_core import paths, proc

NAME = "ClipIt"     # the program's name a person sees; the command, packages and folders are the lowercase clipit
MAC_FILE = "ClipIt"     # ClipIt.app keeps its file name (updates, the Dock's place, links); Finder shows NAME (mac_names)
# What the shortcuts were called before the rename (SMTV, then «Clip It!»): `clipit shortcut` replaces them, never leaves
# them beside the new ones. Only a shortcut that starts ClipIt is touched (OLD_ARGS), never another program's of that name.
OLD_NAMES = ("SMTV", "Clip It!")
OLD_MAC_FILE = "SMTV"
OLD_ENTRY = "smtv"
OLD_MARK = "Made by `smtv shortcut`"
OLD_ARGS = ("-m clipit", "-m smtv")
ENTRY = "clipit"
BUNDLE_ID = "tv.streammoment.smtv"
APP_ID = "ClipIt.ClipIt"     # Windows' taskbar id (AppUserModelID): the window, the shortcuts and the installer's icons share it
WIN_ICON_SIZES = (16, 24, 32, 48, 64, 256)   # icon-<size>.png (scripts/make_icons.py): the logo, drawn at each size
ICONS = Path(__file__).parent / "web" / "icons"
LSREGISTER = "/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister"
MAC_EXEC = MAC_FILE
MARK = "Made by `clipit shortcut`; `clipit shortcut --remove` deletes it."


def _run(argv: list[str]) -> int:
    """A helper command; a missing one is not an error (the shortcut still works)."""
    try:
        return subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=60, **proc.hidden()).returncode
    except (OSError, subprocess.TimeoutExpired):
        return -1


@dataclass
class System:
    platform: str                    # sys.platform: darwin, win32, linux
    home: Path                       # the person's home folder
    python: str                      # the interpreter that runs clipit, windowless on Windows (pythonw)
    env: dict[str, str]              # carried into the started server: PATH (ffmpeg, yt-dlp, codex) and CLIPIT_HOME if set
    data: Path                       # ClipIt's own folder (icons for Windows and Linux live here)
    run: Callable[[list[str]], int] = _run
    desktop: Path | None = None      # Linux: the desktop folder, if there is one
    made: list[str] = field(default_factory=list)
    win: Any = None                  # Windows: winlink (shortcuts through the shell); the tests give a fake


def this_system() -> System:
    platform = sys.platform
    python = sys.executable
    if platform == "win32":
        # the Windows app's ClipIt.exe (pythonw under its name; SMTV.exe before 0.1.1), else the environment's pythonw
        windowless = next((p for p in (Path(sys.executable).with_name(n) for n in ("ClipIt.exe", "SMTV.exe", "pythonw.exe"))
                           if p.exists()),
                          Path(sys.executable))
        python = str(windowless)
    env = {}
    if platform != "win32":
        env["PATH"] = os.environ.get("PATH", "/usr/bin:/bin")
    if os.environ.get("CLIPIT_HOME", "").strip():
        env["CLIPIT_HOME"] = str(Path(os.environ["CLIPIT_HOME"]).expanduser().resolve())
    system = System(platform, Path.home(), python, env, paths.home())
    if platform.startswith("linux"):
        system.desktop = _linux_desktop(system.home)
    return system


def _linux_desktop(home: Path) -> Path | None:
    try:
        out = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        out = ""
    folder = Path(out) if out else home / "Desktop"
    return folder if folder.is_dir() and folder != home else None


def own_shortcut(kind: str) -> bool:
    """Whether ClipIt makes its icon itself (`updates.install_kind()`): installs from uv or pip. The desktop apps never:
    ClipIt.app is its own icon, and the Windows ZIP is portable: nothing of it outside its folder."""
    from .updates import APP_KINDS
    return kind not in APP_KINDS


def hide_parts(top: Path, hide: Callable[[str], None] | None = None, names: tuple[str, ...] = ()) -> list[str]:
    """The Windows ZIP, unpacked by hand: hides what its top holds that a person never opens (the DLLs Windows loads
    before Python, the ._pth; or `names`: data), so Explorer shows ClipIt.exe, the how-to text, app and Clips. Never
    ClipIt.exe, the text or Clips. Returns what it hid; one it cannot mark stays as it is."""
    if hide is None and sys.platform == "win32":
        from .winlink import hide as mark
        hide = mark
    if hide is None:
        return []
    hidden = []
    for f in sorted(top.iterdir()):
        if (f.name in names) if names else (f.is_file() and f.suffix.lower() in (".dll", "._pth")):
            try:
                hide(str(f))
                hidden.append(f.name)
            except OSError:
                continue
    return hidden


def launch_args(system: System, python: str | None = None) -> list[str]:
    return [python or system.python, "-m", "clipit", "app"]


# --- the process name: "ClipIt" in Activity Monitor and ps, not "Python" ---------------------------------------------
# The system names a process after the file it started from. So the icon starts Python through a symlink named ClipIt.
# It lives in the environment's own folder, next to pyvenv.cfg, where Python still finds its packages (not in bin/,
# where `clipit` already is: on macOS ClipIt and clipit are one name).
# macOS framework builds (python.org, Homebrew) start through a small bin/python3.x that runs Resources/Python.app again,
# so the process would be Python.app's, named Python with Python's icon. There ClipIt.app gets its own copy of that inner
# program (about 50 KB): macOS then counts the process as ClipIt.app's, with its name and icon. __PYVENV_LAUNCHER__ tells it
# which environment it belongs to (what the small one does). The copy is tied to the installed Python version: the
# script tries it first and falls back to plain Python, and `clipit shortcut` after a Python upgrade makes it again.

def _framework_app_python(python: str) -> str | None:
    """macOS: the program inside Python.app behind a framework build's bin/python3.x, by a path that survives
    upgrades (Homebrew's opt/ link, not the Cellar version), or None for other builds."""
    p = python
    for _ in range(12):
        inner = os.path.join(os.path.dirname(p), "..", "Resources", "Python.app", "Contents", "MacOS", "Python")
        if os.path.exists(inner):
            return inner
        if not os.path.islink(p):
            return None
        p = os.path.join(os.path.dirname(p), os.readlink(p))
    return None


def _named_python_place(s: System) -> Path:
    venv = Path(s.python).parent.parent
    return (venv if (venv / "pyvenv.cfg").exists() else s.data / "launcher") / MAC_FILE


def named_python(s: System) -> tuple[str, dict[str, str]] | None:
    """The symlink named ClipIt and the environment it needs; None if something else is in its place."""
    link = _named_python_place(s)
    framework = _framework_app_python(s.python) if s.platform == "darwin" else None
    if link.exists() and not link.is_symlink():
        return None
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink():
        link.unlink()
    os.symlink(framework or s.python, link)
    return str(link), ({"__PYVENV_LAUNCHER__": s.python} if framework else {})


MAC_PYTHON = "clipit-python"


def mac_python(s: System, app: Path) -> tuple[str, dict[str, str]] | None:
    """macOS: the copy of a framework build's inner program inside ClipIt.app; otherwise the symlink named ClipIt."""
    inner = _framework_app_python(s.python)
    if not inner:
        return named_python(s)
    copy = app / "Contents" / "MacOS" / MAC_PYTHON
    shutil.copy2(inner, copy)
    return str(copy), {"__PYVENV_LAUNCHER__": s.python}


def _remove_named_python(s: System, name: str = MAC_FILE) -> None:
    link = _named_python_place(s).with_name(name)
    if link.is_symlink():
        link.unlink()


# --- icon files, from the PNGs the page uses ---------------------------------------------------------------------

def icns(pngs: dict[str, bytes]) -> bytes:
    """A macOS .icns made of PNG entries (ic09 = 512 px, ic10 = 1024 px)."""
    body = b"".join(kind.encode("ascii") + struct.pack(">I", len(data) + 8) + data for kind, data in pngs.items())
    return b"icns" + struct.pack(">I", len(body) + 8) + body


def ico(pngs: dict[int, bytes]) -> bytes:
    """A Windows .ico of PNG entries, one per size (Windows Vista and later read PNG inside .ico)."""
    head = struct.pack("<HHH", 0, 1, len(pngs))
    offset = len(head) + 16 * len(pngs)
    entries, body = b"", b""
    for size, png in sorted(pngs.items()):
        side = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", side, side, 0, 0, 1, 32, len(png), offset + len(body))
        body += png
    return head + entries + body


def win_ico() -> bytes:
    """ClipIt's Windows icon in every size Windows asks for."""
    return ico({size: (ICONS / f"icon-{size}.png").read_bytes() for size in WIN_ICON_SIZES})


def window_icon(app: Path, data: Path) -> Path | None:
    """The icon file for ClipIt's window on Windows: the desktop app's own clipit.ico (`paths.app_folder()`), else one made
    in ClipIt's folder (kept apart from the shortcut's, whose presence says the shortcut is made). None when it cannot be
    written."""
    beside = app / "clipit.ico"
    if beside.is_file():
        return beside
    icon = data / "launcher" / "window.ico"
    try:
        body = win_ico()
        if not icon.is_file() or icon.read_bytes() != body:
            icon.parent.mkdir(parents=True, exist_ok=True)
            icon.write_bytes(body)
    except OSError:
        return None
    return icon


# --- macOS ---------------------------------------------------------------------------------------------------------

def _mac_app(s: System) -> Path:
    return s.home / "Applications" / f"{MAC_FILE}.app"


APP_KIND = "ClipItInstallKind"    # in the Info.plist of ClipIt.app from the .dmg (install/app/build.py)


def _is_ours(app: Path) -> bool:
    """ClipIt.app made by `clipit shortcut`. The app from the .dmg carries the same identifier but is a whole program, not
    an icon: it is never replaced or removed from here."""
    try:
        info = plistlib.loads((app / "Contents" / "Info.plist").read_bytes())
    except (OSError, ValueError, plistlib.InvalidFileException):
        return False
    return info.get("CFBundleIdentifier") == BUNDLE_ID and APP_KIND not in info


def mac_script(s: System, named: tuple[str, dict[str, str]] | None = None) -> str:
    lines = ["#!/bin/sh", f"# {MARK}"]
    lines += [f"export {k}={shlex.quote(v)}" for k, v in sorted(s.env.items())]
    # `exec`: the process macOS started for ClipIt.app becomes ClipIt itself, so the Dock shows it while its window is open
    # and a second click brings that window forward. Arguments (from Finder or elsewhere) are never passed on.
    lines += ['cd "$HOME" || exit 1']
    plain = "exec " + " ".join(shlex.quote(a) for a in launch_args(s)) + " </dev/null >/dev/null 2>&1"
    if named:
        link, env = named
        # Python under ClipIt's name; if it no longer starts (Python was upgraded or removed), plain Python still starts ClipIt.
        lines += [*(f"export {k}={shlex.quote(v)}" for k, v in sorted(env.items())),
                  f"if {shlex.quote(link)} -c '' >/dev/null 2>&1; then",
                  "  exec " + " ".join(shlex.quote(a) for a in launch_args(s, python=link)) + " </dev/null >/dev/null 2>&1",
                  "fi", plain]
    else:
        lines.append(plain)
    return "\n".join(lines + [""])


def mac_info(s: System) -> dict:
    from . import __version__
    return {
        "CFBundleIdentifier": BUNDLE_ID, "CFBundleName": NAME, "CFBundleDisplayName": MAC_FILE, "LSHasLocalizedDisplayName": True,
        "CFBundleExecutable": MAC_EXEC,
        "CFBundleIconFile": "clipit", "CFBundlePackageType": "APPL", "CFBundleShortVersionString": __version__.split(".dev")[0],
        "CFBundleInfoDictionaryVersion": "6.0", "LSMinimumSystemVersion": "11.0", "NSHighResolutionCapable": True,
        "LSApplicationCategoryType": "public.app-category.video",
    }


MAC_LANGUAGES = ("en", "ru", "Base")


def mac_names(resources: Path) -> None:
    """Finder, Launchpad and the Dock show «ClipIt» while the file stays ClipIt.app: Info.plist names the file
    (CFBundleDisplayName must match it) and says the name is localized; each language's InfoPlist.strings gives NAME."""
    text = f'"CFBundleDisplayName" = "{NAME}";\n"CFBundleName" = "{NAME}";\n'
    for lang in MAC_LANGUAGES:
        (resources / f"{lang}.lproj").mkdir(parents=True, exist_ok=True)
        (resources / f"{lang}.lproj" / "InfoPlist.strings").write_text(text, encoding="utf-8")


def _mac_install(s: System) -> None:
    app = _mac_app(s)
    if app.exists() and not _is_ours(app):
        raise FileExistsError(f"{app} exists and is not made by clipit: move it away, then run clipit shortcut again")
    if app.exists():
        shutil.rmtree(app)
    (app / "Contents" / "MacOS").mkdir(parents=True)
    (app / "Contents" / "Resources").mkdir()
    (app / "Contents" / "Info.plist").write_bytes(plistlib.dumps(mac_info(s)))
    mac_names(app / "Contents" / "Resources")
    script = app / "Contents" / "MacOS" / MAC_EXEC
    script.write_text(mac_script(s, mac_python(s, app)), encoding="utf-8")
    script.chmod(0o755)
    icon = app / "Contents" / "Resources" / "clipit.icns"
    icon.write_bytes(icns({"ic09": (ICONS / "icon-mac-512.png").read_bytes(), "ic10": (ICONS / "icon-mac-1024.png").read_bytes()}))
    # A local signature (ad-hoc: no certificate, nothing paid), with ClipIt's identifier on the Python copy too: macOS lets
    # only a signed app send notifications under its own name and icon. Without codesign, notifications fall back to
    # osascript (Script Editor's icon).
    copy = app / "Contents" / "MacOS" / MAC_PYTHON
    if copy.exists():
        s.run(["codesign", "--force", "--sign", "-", "--identifier", BUNDLE_ID, str(copy)])
    s.run(["codesign", "--force", "--sign", "-", str(app)])
    s.run([LSREGISTER, "-f", str(app)])     # Launchpad and Spotlight know it at once, not after the next login
    s.made.append(str(app))


def _mac_remove(s: System) -> None:
    app = _mac_app(s)
    if _is_ours(app):
        s.run([LSREGISTER, "-u", str(app)])
        shutil.rmtree(app)
        s.made.append(str(app))
    _remove_named_python(s)
    _mac_remove_old(s)


def _mac_old_app(s: System) -> Path:
    return s.home / "Applications" / f"{OLD_MAC_FILE}.app"


def _mac_remove_old(s: System) -> None:
    """The icon an older version made (SMTV.app in ~/Applications, and its Python's symlink): replaced by ClipIt.app. The app
    from the .dmg has `APP_KIND` and is not touched (`_is_ours`)."""
    app = _mac_old_app(s)
    if _is_ours(app):
        s.run([LSREGISTER, "-u", str(app)])
        shutil.rmtree(app)
        s.made.append(f"{app} (the old icon)")
    _remove_named_python(s, OLD_MAC_FILE)


# --- Windows -------------------------------------------------------------------------------------------------------

def _win_icon(s: System) -> Path:
    return s.data / "launcher" / "clipit.ico"


def _winlink(s: System) -> Any:
    if s.win is None:
        from . import winlink
        s.win = winlink
    return s.win


def _lnk_paths(s: System, names: tuple[str, ...] = (NAME,)) -> list[Path]:
    return [Path(folder) / f"{name}.lnk" for folder in _winlink(s).folders() if folder for name in names]


def _remove_ours(s: System, names: tuple[str, ...]) -> None:
    """Only a shortcut ClipIt made (it starts `-m clipit`, or `-m smtv` before the rename): another program's shortcut of
    that name stays."""
    for lnk in _lnk_paths(s, names):
        if lnk.exists() and any(a in _winlink(s).arguments(str(lnk)) for a in OLD_ARGS):
            lnk.unlink()


def _win_install(s: System) -> None:
    icon = _win_icon(s)
    icon.parent.mkdir(parents=True, exist_ok=True)
    icon.write_bytes(win_ico())
    args = subprocess.list2cmdline(launch_args(s)[1:])
    paths_ = _lnk_paths(s)
    if not paths_:
        raise RuntimeError(f"could not make {NAME}.lnk: Windows named no desktop or Start menu folder")
    try:
        for lnk in paths_:
            _winlink(s).save(str(lnk), s.python, args, str(s.home), str(icon), APP_ID, NAME)
        _remove_ours(s, OLD_NAMES)                 # the shortcuts of older versions (SMTV, Clip It!): the new ones replace them
    except OSError as e:
        raise RuntimeError(f"could not make {NAME}.lnk ({e})") from e
    s.made.append(f"{NAME}.lnk on the desktop and in the Start menu")


def _win_remove(s: System) -> None:
    try:
        _remove_ours(s, (NAME, *OLD_NAMES))
    except OSError as e:
        raise RuntimeError(f"could not remove {NAME}.lnk ({e})") from e
    _win_icon(s).unlink(missing_ok=True)
    s.made.append(f"{NAME}.lnk")


# --- Linux ---------------------------------------------------------------------------------------------------------

_RESERVED = set(" \t\n\"'\\><~|&;$*?#()`")


def exec_arg(arg: str) -> str:
    """One argument of a .desktop Exec line (Desktop Entry spec: quoting, then the string escape of backslashes)."""
    arg = arg.replace("%", "%%")
    if arg and not (_RESERVED & set(arg)):
        return arg
    quoted = '"' + "".join("\\" + c if c in '"`$\\' else c for c in arg) + '"'
    return quoted.replace("\\", "\\\\")


def _xdg(s: System, var: str, default: str) -> Path:
    value = os.environ.get(var, "").strip()
    return Path(value) if value else s.home / default


def _linux_entry_path(s: System) -> Path:
    return _xdg(s, "XDG_DATA_HOME", ".local/share") / "applications" / f"{ENTRY}.desktop"


def _linux_icon(s: System) -> Path:
    return _xdg(s, "XDG_DATA_HOME", ".local/share") / "icons" / "hicolor" / "256x256" / "apps" / f"{ENTRY}.png"


def linux_entry(s: System, python: str | None = None) -> str:
    argv = launch_args(s, python)
    if s.env:
        argv = ["env", *(f"{k}={v}" for k, v in sorted(s.env.items())), *argv]
    lines = ["[Desktop Entry]", f"# {MARK}", "Type=Application", f"Name={NAME}", "Comment=Stream clips on this computer",
             "Exec=" + " ".join(exec_arg(a) for a in argv), f"Icon={_linux_icon(s)}", "Terminal=false",
             "StartupNotify=true", "StartupWMClass=ClipIt", "Categories=AudioVideo;Video;"]
    return "\n".join(lines) + "\n"


def _linux_install(s: System) -> None:
    icon = _linux_icon(s)
    icon.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ICONS / "icon-256.png", icon)
    entry = _linux_entry_path(s)
    entry.parent.mkdir(parents=True, exist_ok=True)
    named = named_python(s)
    python = named[0] if named else None
    entry.write_text(linux_entry(s, python=python), encoding="utf-8")
    entry.chmod(0o755)
    s.made.append(str(entry))
    s.run(["update-desktop-database", str(entry.parent)])
    if s.desktop:
        copy = s.desktop / entry.name
        copy.write_text(linux_entry(s, python=python), encoding="utf-8")
        copy.chmod(0o755)
        s.run(["gio", "set", str(copy), "metadata::trusted", "true"])   # GNOME: start on double-click without asking
        s.made.append(str(copy))


def _unlink_ours(s: System, files: list[Path]) -> None:
    for f in files:
        if f.exists() and (f.suffix != ".desktop" or any(m in f.read_text(encoding="utf-8", errors="replace") for m in (MARK, OLD_MARK))):
            f.unlink()
            s.made.append(str(f))


def _linux_remove_old(s: System) -> None:
    """The menu entry, desktop copy and icon of the old name (smtv.desktop, smtv.png)."""
    _unlink_ours(s, [_linux_entry_path(s).with_name(f"{OLD_ENTRY}.desktop"), _linux_icon(s).with_name(f"{OLD_ENTRY}.png"),
                     *([s.desktop / f"{OLD_ENTRY}.desktop"] if s.desktop else [])])
    _remove_named_python(s, OLD_MAC_FILE)


def _linux_remove(s: System) -> None:
    _unlink_ours(s, [_linux_entry_path(s), _linux_icon(s), *([s.desktop / f"{ENTRY}.desktop"] if s.desktop else [])])
    _linux_remove_old(s)
    s.run(["update-desktop-database", str(_linux_entry_path(s).parent)])
    _remove_named_python(s)


# --- the commands --------------------------------------------------------------------------------------------------

def _kind(s: System) -> str:
    if s.platform == "darwin":
        return "mac"
    if s.platform == "win32":
        return "win"
    if s.platform.startswith("linux") or "bsd" in s.platform:
        return "linux"
    raise RuntimeError(f"no shortcuts for {s.platform}: start the page with `clipit serve`")


def install(s: System) -> list[str]:
    kind = _kind(s)
    {"mac": _mac_install, "win": _win_install, "linux": _linux_install}[kind](s)
    if kind == "mac":
        _mac_remove_old(s)
    elif kind == "linux":
        _linux_remove_old(s)
    return s.made


def remove(s: System) -> list[str]:
    {"mac": _mac_remove, "win": _win_remove, "linux": _linux_remove}[_kind(s)](s)
    return s.made


def has_legacy(s: System) -> bool:
    """Whether an icon of an older version (SMTV) is still on this computer: `clipit shortcut` replaces it."""
    try:
        kind = _kind(s)
    except RuntimeError:
        return False
    if kind == "mac":
        return _is_ours(_mac_old_app(s))
    if kind == "win":
        return any(lnk.exists() and any(a in _winlink(s).arguments(str(lnk)) for a in OLD_ARGS)
                   for lnk in _lnk_paths(s, OLD_NAMES))
    return (_linux_entry_path(s).parent / f"{OLD_ENTRY}.desktop").exists()


def installed(s: System) -> bool:
    """Whether the ClipIt icon is on this computer (made by `clipit shortcut`)."""
    try:
        kind = _kind(s)
    except RuntimeError:
        return False
    if kind == "mac":
        return _is_ours(_mac_app(s))
    if kind == "win":
        return _win_icon(s).exists()
    return _linux_entry_path(s).exists()
