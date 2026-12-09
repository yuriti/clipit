"""What ClipIt keeps from the old name SMTV (clipit_core/legacy.py): old environment variables, the data folder, the
keychain entry, the settings section and the entry point groups of 0.2.x. Nothing of a person's is ever deleted."""
from __future__ import annotations

import types
from pathlib import Path

import pytest

from clipit_core import legacy, paths, settings


def test_old_environment_names_work_and_the_new_ones_win():
    env = {"SMTV_HOME": "/old", "SMTV_LANG": "ru", "CLIPIT_LANG": "en", "OTHER": "x"}
    taken = legacy.adopt_env(env)
    assert taken == ["SMTV_HOME"]
    assert env["CLIPIT_HOME"] == "/old" and env["CLIPIT_LANG"] == "en"      # a new name already set is never overwritten
    assert "SMTV_HOME" in env                                              # the old ones are left where they are


def test_importing_the_core_took_over_the_old_names_of_this_process(monkeypatch):
    monkeypatch.setenv("SMTV_NO_SHORTCUT", "1")
    monkeypatch.delenv("CLIPIT_NO_SHORTCUT", raising=False)
    legacy.adopt_env()
    import os
    assert os.environ["CLIPIT_NO_SHORTCUT"] == "1"
    monkeypatch.delenv("CLIPIT_NO_SHORTCUT")


def test_the_old_data_folder_becomes_the_new_one_once_and_is_logged(tmp_path, capsys):
    old, new = tmp_path / "smtv", tmp_path / "clipit"
    (old / "data").mkdir(parents=True)
    (old / "settings.json").write_text("{}", encoding="utf-8")
    assert legacy.move_folder(old, new) == "moved"
    assert not old.exists() and (new / "settings.json").read_text(encoding="utf-8") == "{}" and (new / "data").is_dir()
    assert "moved" in (new / "logs" / legacy.LOG_NAME).read_text(encoding="utf-8")
    assert "clipit: moved" in capsys.readouterr().err
    assert legacy.move_folder(old, new) == "none"                          # nothing left to move


def test_when_both_folders_exist_the_new_one_is_kept_and_the_old_one_is_untouched(tmp_path):
    old, new = tmp_path / "smtv", tmp_path / "clipit"
    old.mkdir()
    (old / "settings.json").write_text('{"old": 1}', encoding="utf-8")
    new.mkdir()
    (new / "settings.json").write_text('{"new": 1}', encoding="utf-8")
    assert legacy.move_folder(old, new) == "both"
    assert (old / "settings.json").read_text(encoding="utf-8") == '{"old": 1}'
    assert (new / "settings.json").read_text(encoding="utf-8") == '{"new": 1}'
    log = (new / "logs" / legacy.LOG_NAME).read_text(encoding="utf-8")
    assert "left untouched" in log
    legacy.move_folder(old, new)
    assert (new / "logs" / legacy.LOG_NAME).read_text(encoding="utf-8") == log      # said once, not at every start


def test_a_folder_that_cannot_be_renamed_is_copied_and_the_old_one_stays(tmp_path, monkeypatch):
    old, new = tmp_path / "smtv", tmp_path / "clipit"
    (old / "models").mkdir(parents=True)
    (old / "models" / "m.bin").write_bytes(b"1234")
    real = Path.rename

    def rename(self, target):
        if self == old:
            raise PermissionError("in use")
        return real(self, target)
    monkeypatch.setattr(Path, "rename", rename)
    assert legacy.move_folder(old, new) == "copied"
    assert (old / "models" / "m.bin").exists() and (new / "models" / "m.bin").read_bytes() == b"1234"
    assert not (tmp_path / "clipit.migrating").exists()


def test_a_copy_that_fails_changes_nothing_and_says_so(tmp_path, monkeypatch, capsys):
    old, new = tmp_path / "smtv", tmp_path / "clipit"
    old.mkdir()
    (old / "a").write_text("x", encoding="utf-8")
    monkeypatch.setattr(Path, "rename", lambda self, t: (_ for _ in ()).throw(PermissionError("in use")))

    def boom(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr("shutil.copytree", boom)
    assert legacy.move_folder(old, new) == "failed"
    assert (old / "a").exists() and not new.exists() and not (tmp_path / "clipit.migrating").exists()
    assert "untouched" in capsys.readouterr().err


@pytest.mark.parametrize("platform, base", [("darwin", "Library/Application Support"), ("linux", ".local/share")])
def test_each_system_moves_its_own_folder(tmp_path, platform, base):
    (tmp_path / base / "smtv").mkdir(parents=True)
    assert legacy.migrate_folders(platform, home=tmp_path, environ={}) == {str(tmp_path / base / "smtv"): "moved"}
    assert (tmp_path / base / "clipit").is_dir()


def test_windows_moves_the_data_and_the_folder_of_the_key_file(tmp_path):
    env = {"APPDATA": str(tmp_path / "Roaming"), "LOCALAPPDATA": str(tmp_path / "Local")}
    (tmp_path / "Roaming" / "smtv").mkdir(parents=True)
    (tmp_path / "Local" / "smtv").mkdir(parents=True)
    (tmp_path / "Local" / "smtv" / "secrets.key").write_text("k", encoding="utf-8")
    result = legacy.migrate_folders("win32", home=tmp_path, environ=env)
    assert set(result.values()) == {"moved"}
    assert paths.secrets_key_file.__name__ and (tmp_path / "Local" / "clipit" / "secrets.key").read_text(encoding="utf-8") == "k"


def test_home_migrates_once_per_process_and_never_with_an_own_home(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(legacy, "migrate_folders", lambda *a, **k: calls.append(1) or {})
    monkeypatch.setattr(paths, "_migrated", False)
    monkeypatch.setenv("CLIPIT_HOME", str(tmp_path))
    paths.home()
    assert calls == [] and paths._migrated is False
    monkeypatch.delenv("CLIPIT_HOME")
    monkeypatch.setattr(paths, "portable_top", lambda *a: None)
    paths.home()
    paths.home()
    assert calls == [1]


def test_the_tools_section_smtv_becomes_clipit_and_the_new_keys_win():
    tools = {"smtv": {"device_id": "d", "update_check": False}, "vodcut": {"a": 1}}
    assert legacy.migrate_tools_section(tools) is True
    assert tools == {"clipit": {"device_id": "d", "update_check": False}, "vodcut": {"a": 1}}
    both = {"smtv": {"x": 1, "y": 1}, "clipit": {"x": 2}}
    legacy.migrate_tools_section(both)
    assert both == {"clipit": {"x": 2, "y": 1}}
    assert legacy.migrate_tools_section({"clipit": {}}) is False


def test_settings_of_0_2_read_with_their_program_section_renamed(tmp_path, monkeypatch):
    monkeypatch.setenv("CLIPIT_HOME", str(tmp_path))
    (tmp_path / "settings.json").write_text('{"providers": [], "tools": {"smtv": {"device_id": "d"}}}', encoding="utf-8")
    s = settings.Settings.load()
    assert s.tools == {"clipit": {"device_id": "d"}}
    s.save()
    assert '"smtv"' not in (tmp_path / "settings.json").read_text(encoding="utf-8")


class FakeKeyring:
    def __init__(self, entries):
        self.entries, self.fail_write = dict(entries), False

    def get_password(self, service, name):
        return self.entries.get((service, name))

    def set_password(self, service, name, value):
        if self.fail_write:
            raise RuntimeError("keychain locked")
        self.entries[(service, name)] = value

    def delete_password(self, service, name):
        self.entries.pop((service, name))


def test_a_key_in_the_old_keychain_entry_moves_to_the_new_one_and_only_then_goes(monkeypatch):
    kr = FakeKeyring({("smtv", "openai_api_key"): "sk-1"})
    monkeypatch.setattr(settings, "_keyring", lambda: kr)
    monkeypatch.delenv("CLIPIT_OPENAI_API_KEY", raising=False)
    assert settings.get_secret("openai_api_key") == "sk-1"
    assert kr.entries == {("clipit", "openai_api_key"): "sk-1"}
    assert settings.get_secret("openai_api_key") == "sk-1"


def test_a_key_stays_in_the_old_entry_when_the_new_write_fails(monkeypatch):
    kr = FakeKeyring({("smtv", "openai_api_key"): "sk-1"})
    kr.fail_write = True
    monkeypatch.setattr(settings, "_keyring", lambda: kr)
    monkeypatch.delenv("CLIPIT_OPENAI_API_KEY", raising=False)
    assert settings.get_secret("openai_api_key") == "sk-1"             # still usable
    assert kr.entries == {("smtv", "openai_api_key"): "sk-1"}          # and not lost


def test_forgetting_a_key_forgets_the_old_entry_too(monkeypatch, tmp_path):
    monkeypatch.setenv("CLIPIT_HOME", str(tmp_path))
    kr = FakeKeyring({("smtv", "k"): "v", ("clipit", "k"): "v"})
    monkeypatch.setattr(settings, "_keyring", lambda: kr)
    settings.delete_secret("k")
    assert kr.entries == {}


def test_tools_and_subscribers_of_0_2_are_found_under_the_old_group_too(monkeypatch):
    def fake(group):
        return {"clipit.tools": [types.SimpleNamespace(name="vodcut", group="new")],
                "smtv.tools": [types.SimpleNamespace(name="vodcut", group="old"), types.SimpleNamespace(name="livecut", group="old")]}.get(group, [])
    monkeypatch.setattr(legacy.metadata, "entry_points", lambda group: fake(group))
    found = legacy.entry_points("clipit.tools")
    assert [(e.name, e.group) for e in found] == [("vodcut", "new"), ("livecut", "old")]      # the new group wins on a clash
