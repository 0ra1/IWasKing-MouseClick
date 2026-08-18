from __future__ import annotations

import json
import re
from configparser import ConfigParser
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable


CONFIG_SUFFIX = ".json"
INVALID_PROFILE_CHARS = re.compile(r'[\\/:*?"<>|\r\n]')


DEFAULT_SHORTCUTS = [
    {"keys": ["f2"], "x": 1894, "y": 55, "name": "移动"},
    {"keys": ["f3"], "x": 1894, "y": 153, "name": "笔"},
    {"keys": ["f6"], "x": 1894, "y": 245, "name": "文本选择"},
    {"keys": ["f4"], "x": 959, "y": 992, "name": "高亮"},
    {"keys": ["f5"], "x": 1013, "y": 991, "name": "下划线"},
]


def normalize_keys(keys: Iterable[str]) -> tuple[str, ...]:
    cleaned = {str(key).strip().lower() for key in keys if str(key).strip()}
    return tuple(sorted(cleaned))


def combo_from_keys(keys: Iterable[str]) -> str:
    return "+".join(normalize_keys(keys))


@dataclass(frozen=True, slots=True)
class Shortcut:
    keys: tuple[str, ...]
    x: int
    y: int
    name: str = ""

    @property
    def combo(self) -> str:
        return combo_from_keys(self.keys)

    @classmethod
    def from_mapping(cls, value: dict) -> "Shortcut":
        if not isinstance(value, dict):
            raise TypeError("快捷键配置必须是对象")
        return cls(
            keys=normalize_keys(value.get("keys", [])),
            x=int(value["x"]),
            y=int(value["y"]),
            name=str(value.get("name", "")).strip(),
        )

    def to_mapping(self) -> dict:
        return {
            "keys": list(self.keys),
            "x": self.x,
            "y": self.y,
            "name": self.name,
        }


class ProfileStore:
    """Owns profiles, shortcut persistence, and automatic profile switching."""

    def __init__(
        self,
        base_dir: Path,
        foreground_title: Callable[[], str] | None = None,
    ) -> None:
        self.base_dir = Path(base_dir)
        self.config_dir = self.base_dir / "configuration"
        self.default_ini = self.base_dir / "default.ini"
        self.foreground_title = foreground_title or (lambda: "")
        self.auto_mode = False
        self.current_name = "default"
        self.shortcuts: dict[str, Shortcut] = {}

        self.config_dir.mkdir(parents=True, exist_ok=True)
        self._ensure_first_profile()
        self._load_preferences()
        self.load_current()

    @property
    def current_path(self) -> Path:
        return self.config_dir / f"{self.current_name}{CONFIG_SUFFIX}"

    def _ensure_first_profile(self) -> None:
        if self.profile_names():
            return
        self._write_profile("default", [Shortcut.from_mapping(item) for item in DEFAULT_SHORTCUTS])

    def _load_preferences(self) -> None:
        cfg = ConfigParser()
        if self.default_ini.exists():
            try:
                cfg.read(self.default_ini, encoding="utf-8")
            except (OSError, UnicodeError):
                cfg = ConfigParser()

        names = self.profile_names()
        preferred = cfg.get("default", "name", fallback="")
        self.current_name = preferred if preferred in names else names[0]
        self.auto_mode = cfg.getboolean("default", "auto_mode", fallback=False)

    def save_preferences(self) -> None:
        cfg = ConfigParser()
        cfg["default"] = {
            "name": self.current_name,
            "auto_mode": "yes" if self.auto_mode else "no",
        }
        with self.default_ini.open("w", encoding="utf-8") as stream:
            cfg.write(stream)

    def profile_names(self) -> list[str]:
        names = [path.stem for path in self.config_dir.glob(f"*{CONFIG_SUFFIX}")]
        return sorted(names, key=str.casefold)

    def _read_profile(self, name: str) -> list[Shortcut]:
        path = self.config_dir / f"{name}{CONFIG_SUFFIX}"
        try:
            with path.open("r", encoding="utf-8") as stream:
                raw = json.load(stream)
        except (FileNotFoundError, json.JSONDecodeError, OSError, UnicodeError):
            return []

        result: list[Shortcut] = []
        for item in raw if isinstance(raw, list) else []:
            try:
                shortcut = Shortcut.from_mapping(item)
            except (KeyError, TypeError, ValueError):
                continue
            if shortcut.keys:
                result.append(shortcut)
        return result

    def _write_profile(self, name: str, shortcuts: Iterable[Shortcut]) -> None:
        path = self.config_dir / f"{name}{CONFIG_SUFFIX}"
        payload = [item.to_mapping() for item in shortcuts]
        temporary = path.with_suffix(f"{CONFIG_SUFFIX}.tmp")
        with temporary.open("w", encoding="utf-8") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
        temporary.replace(path)

    def load_current(self) -> None:
        items = self._read_profile(self.current_name)
        self.shortcuts = {item.combo: item for item in items if item.combo}

    def save_current(self) -> None:
        self._write_profile(self.current_name, self.shortcuts.values())

    def list_shortcuts(self) -> list[Shortcut]:
        return list(self.shortcuts.values())

    def add(self, keys: Iterable[str], x: int, y: int, name: str) -> str:
        shortcut = Shortcut(normalize_keys(keys), int(x), int(y), name.strip())
        if not shortcut.keys:
            raise ValueError("快捷键不能为空")
        self.shortcuts[shortcut.combo] = shortcut
        self.save_current()
        return shortcut.combo

    def delete(self, combo: str) -> bool:
        if combo not in self.shortcuts:
            return False
        del self.shortcuts[combo]
        self.save_current()
        return True

    def modify(
        self,
        old_combo: str,
        keys: Iterable[str],
        x: int,
        y: int,
        name: str,
    ) -> Shortcut | None:
        previous = self.shortcuts.pop(old_combo, None)
        if previous is None:
            return None
        replacement = Shortcut(normalize_keys(keys), int(x), int(y), name.strip())
        if not replacement.keys:
            self.shortcuts[old_combo] = previous
            raise ValueError("快捷键不能为空")
        self.shortcuts[replacement.combo] = replacement
        self.save_current()
        return previous

    def clear(self) -> None:
        self.shortcuts.clear()
        self.save_current()

    def restore_factory_defaults(self) -> None:
        self.shortcuts = {
            item.combo: item for item in (Shortcut.from_mapping(value) for value in DEFAULT_SHORTCUTS)
        }
        self.save_current()

    @staticmethod
    def validate_profile_name(name: str) -> str:
        value = name.strip()
        if not value:
            raise ValueError("配置名称不能为空")
        if value in {".", ".."} or INVALID_PROFILE_CHARS.search(value):
            raise ValueError("配置名称包含无效字符")
        if len(value) > 80:
            raise ValueError("配置名称不能超过 80 个字符")
        return value

    def switch_profile(self, name: str) -> bool:
        if name not in self.profile_names():
            return False
        self.current_name = name
        self.load_current()
        self.save_preferences()
        return True

    def create_profile(self, name: str) -> bool:
        clean_name = self.validate_profile_name(name)
        if clean_name in self.profile_names():
            return False
        self._write_profile(clean_name, [])
        self.current_name = clean_name
        self.shortcuts = {}
        self.save_preferences()
        return True

    def delete_profile(self, name: str) -> bool:
        names = self.profile_names()
        if len(names) <= 1 or name not in names:
            return False
        path = self.config_dir / f"{name}{CONFIG_SUFFIX}"
        if name == self.current_name:
            next_name = next(item for item in names if item != name)
            self.current_name = next_name
            self.load_current()
        path.unlink()
        self.save_preferences()
        return True

    def set_default(self, name: str) -> bool:
        if name not in self.profile_names():
            return False
        self.current_name = name
        self.save_preferences()
        return True

    @staticmethod
    def safe_window_title(title: str) -> str:
        return INVALID_PROFILE_CHARS.sub("", title.strip())

    def auto_switch_if_needed(self) -> bool:
        if not self.auto_mode:
            return False
        try:
            safe_title = self.safe_window_title(self.foreground_title())
        except Exception:
            return False
        if not safe_title or safe_title == self.current_name:
            return False
        names = {name.casefold(): name for name in self.profile_names()}
        match = names.get(safe_title.casefold())
        return bool(match and self.switch_profile(match))
