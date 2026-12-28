"""Copy selected text only on an explicit Windows hotkey."""
import ctypes as ct
from ctypes import wintypes as win
import time

from .clipboard_tools import read_clipboard

user32 = ct.WinDLL("user32", use_last_error=True)
user32.GetForegroundWindow.restype = win.HWND
user32.GetClipboardSequenceNumber.restype = win.DWORD
user32.GetAsyncKeyState.restype = win.SHORT
user32.GetClassNameW.argtypes = (win.HWND, win.LPWSTR, ct.c_int)
CTRL, SHIFT, ALT = 0x11, 0x10, 0x12
INPUT_KEYBOARD, KEYUP = 1, 2
user32.SetForegroundWindow.argtypes = (win.HWND,)
user32.SetForegroundWindow.restype = win.BOOL

class Keyboard(ct.Structure):
    _fields_ = [("key", win.WORD), ("scan", win.WORD), ("flags", win.DWORD),
                ("time", win.DWORD), ("extra", ct.c_size_t)]


class Mouse(ct.Structure):
    # Windows sizes the INPUT union for its largest member.
    _fields_ = [("x", win.LONG), ("y", win.LONG), ("data", win.DWORD),
                ("flags", win.DWORD), ("time", win.DWORD), ("extra", ct.c_size_t)]


class Payload(ct.Union):
    _fields_ = [("keyboard", Keyboard), ("mouse", Mouse)]


class Input(ct.Structure):
    _fields_ = [("kind", win.DWORD), ("data", Payload)]


user32.SendInput.argtypes = (win.UINT, ct.POINTER(Input), ct.c_int)
user32.SendInput.restype = win.UINT


def send_copy():
    keys = [(CTRL, 0), (ord("C"), 0), (ord("C"), KEYUP), (CTRL, KEYUP)]
    batch = (Input * len(keys))()
    for event, (key, flags) in zip(batch, keys):
        event.kind = INPUT_KEYBOARD
        event.data.keyboard = Keyboard(key, 0, flags)
    return user32.SendInput(len(keys), batch, ct.sizeof(Input)) == len(keys)


def capture_selection():
    """Return fresh copied text or an empty string for manual entry."""
    source = user32.GetForegroundWindow()
    name = ct.create_unicode_buffer(256)
    if not source or not user32.GetClassNameW(source, name, len(name)):
        return ""
    # Ctrl+C can interrupt a running command in terminal windows.
    if name.value in {"ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS"}:
        return ""
    deadline = time.monotonic() + 1.5
    while any(user32.GetAsyncKeyState(k) & 0x8000 for k in (CTRL, SHIFT, ALT, ord("Q"))):
        if time.monotonic() >= deadline:
            return ""
        time.sleep(0.015)

    before = user32.GetClipboardSequenceNumber()
    if source != user32.GetForegroundWindow() or not send_copy():
        return ""
    deadline = time.monotonic() + 0.6
    while time.monotonic() < deadline:
        if source != user32.GetForegroundWindow():
            break
        if user32.GetClipboardSequenceNumber() != before:
            text = read_clipboard()
            if text.strip():
                return text
        time.sleep(0.02)
    return ""


def get_active_window():
    return user32.GetForegroundWindow()


def restore_window(window):
    if not window:
        return False

    user32.SetForegroundWindow(window)

    time.sleep(0.2)

    return get_active_window() == window


def send_paste():
    keys = [
        (CTRL, 0),
        (ord("V"), 0),
        (ord("V"), KEYUP),
        (CTRL, KEYUP)
    ]

    batch = (Input * len(keys))()

    for event, (key, flags) in zip(batch, keys):
        event.kind = INPUT_KEYBOARD
        event.data.keyboard = Keyboard(key, 0, flags)

    return user32.SendInput(
        len(keys), batch, ct.sizeof(Input)
    ) == len(keys)