from __future__ import annotations

import ctypes
import time

import win32api
import win32con
import win32gui


def enable_dpi_awareness() -> None:
    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            return


def click_at(x: int, y: int) -> None:
    previous = win32api.GetCursorPos()
    try:
        win32api.SetCursorPos((int(x), int(y)))
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.02)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    finally:
        win32api.SetCursorPos(previous)


def cursor_position() -> tuple[int, int]:
    return tuple(win32api.GetCursorPos())


def foreground_window_title() -> str:
    handle = win32gui.GetForegroundWindow()
    return win32gui.GetWindowText(handle)
