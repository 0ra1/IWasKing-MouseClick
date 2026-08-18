import json
from pathlib import Path

import pytest

from iwasking_mouseclick.core import ProfileStore, Shortcut, combo_from_keys


def test_profile_and_shortcut_lifecycle(tmp_path: Path) -> None:
    store = ProfileStore(tmp_path)
    assert store.profile_names() == ["default"]
    assert {item.combo for item in store.list_shortcuts()} == {"f2", "f3", "f4", "f5", "f6"}

    combo = store.add(["ctrl", "2"], 120, 240, "红笔")
    assert combo == "2+ctrl"
    assert store.shortcuts[combo].name == "红笔"

    previous = store.modify(combo, ["ctrl", "3"], 300, 400, "蓝笔")
    assert previous is not None
    assert "3+ctrl" in store.shortcuts
    assert store.delete("3+ctrl") is True

    assert store.create_profile("演示") is True
    assert store.current_name == "演示"
    assert store.delete_profile("演示") is True
    assert store.current_name == "default"


def test_auto_switch_matches_window_title(tmp_path: Path) -> None:
    title = "Microsoft Whiteboard"
    store = ProfileStore(tmp_path, foreground_title=lambda: title)
    assert store.create_profile(title) is True
    assert store.switch_profile("default") is True
    store.auto_mode = True
    assert store.auto_switch_if_needed() is True
    assert store.current_name == title


def test_invalid_profile_name_is_rejected(tmp_path: Path) -> None:
    store = ProfileStore(tmp_path)
    with pytest.raises(ValueError, match="无效字符"):
        store.create_profile("bad/name")


def test_preferences_and_shortcuts_survive_restart(tmp_path: Path) -> None:
    store = ProfileStore(tmp_path)
    store.add(["shift", "ctrl", "f8"], 960, 540, "演示")
    store.auto_mode = True
    store.save_preferences()

    restored = ProfileStore(tmp_path)
    assert restored.auto_mode is True
    assert restored.shortcuts["ctrl+f8+shift"] == Shortcut(
        ("ctrl", "f8", "shift"), 960, 540, "演示"
    )


def test_broken_profile_entries_are_ignored(tmp_path: Path) -> None:
    config_dir = tmp_path / "configuration"
    config_dir.mkdir()
    payload = [
        {"keys": ["f9"], "x": 10, "y": 20, "name": "正常"},
        {"keys": [], "x": 1, "y": 2},
        {"keys": ["f10"], "x": "bad", "y": 2},
        "not-an-object",
    ]
    (config_dir / "default.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )

    store = ProfileStore(tmp_path)
    assert list(store.shortcuts) == ["f9"]


def test_last_profile_cannot_be_deleted(tmp_path: Path) -> None:
    store = ProfileStore(tmp_path)
    assert store.delete_profile("default") is False
    assert store.profile_names() == ["default"]


def test_combo_normalization_is_stable() -> None:
    assert combo_from_keys([" Shift ", "CTRL", "shift", "F8"]) == "ctrl+f8+shift"


def test_auto_switch_sanitizes_invalid_filename_characters(tmp_path: Path) -> None:
    store = ProfileStore(tmp_path, foreground_title=lambda: "Drawboard / PDF")
    assert store.create_profile("Drawboard  PDF") is True
    assert store.switch_profile("default") is True
    store.auto_mode = True
    assert store.auto_switch_if_needed() is True
    assert store.current_name == "Drawboard  PDF"
