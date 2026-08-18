import pytest

from iwasking_mouseclick import win_actions


def test_click_at_restores_cursor(monkeypatch) -> None:
    calls: list[tuple] = []

    monkeypatch.setattr(win_actions.win32api, "GetCursorPos", lambda: (12, 34))
    monkeypatch.setattr(
        win_actions.win32api,
        "SetCursorPos",
        lambda position: calls.append(("position", position)),
    )
    monkeypatch.setattr(
        win_actions.win32api,
        "mouse_event",
        lambda flag, x, y, data, extra: calls.append(("mouse", flag)),
    )
    monkeypatch.setattr(win_actions.time, "sleep", lambda _seconds: None)

    win_actions.click_at(100, 200)

    assert calls[0] == ("position", (100, 200))
    assert calls[-1] == ("position", (12, 34))
    assert [item[0] for item in calls].count("mouse") == 2


def test_click_at_restores_cursor_after_failure(monkeypatch) -> None:
    positions: list[tuple[int, int]] = []

    monkeypatch.setattr(win_actions.win32api, "GetCursorPos", lambda: (7, 8))
    monkeypatch.setattr(win_actions.win32api, "SetCursorPos", positions.append)

    def fail(*_args) -> None:
        raise RuntimeError("input failed")

    monkeypatch.setattr(win_actions.win32api, "mouse_event", fail)

    with pytest.raises(RuntimeError, match="input failed"):
        win_actions.click_at(30, 40)

    assert positions == [(30, 40), (7, 8)]
