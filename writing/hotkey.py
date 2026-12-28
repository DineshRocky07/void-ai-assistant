import ctypes
from ctypes import wintypes
from .writing_preview import WritingPreview
from .writing_confirm import WritingConfirm
from PySide6.QtWidgets import QDialog

from .selection import (
    capture_selection,
    get_active_window,
    restore_window,
    send_paste
)

from .clipboard_tools import write_clipboard
from PySide6.QtWidgets import QMessageBox


user32 = ctypes.windll.user32
HOTKEY_ID = 1
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312


def handle_hotkey():

    original_window = get_active_window()

    text = capture_selection()

    confirm = WritingConfirm(text)

    if confirm.exec() != QDialog.DialogCode.Accepted:
        return

    selected_text = confirm.editor.toPlainText()

    if not selected_text.strip():
        return

    window = WritingPreview(selected_text)

    result = window.exec()

    if result == 2:

        improved = window.editor.toPlainText()

        if (
            text.strip()
            and restore_window(original_window)
            and capture_selection() == text
            and get_active_window() == original_window
        ):
            write_clipboard(improved)

            if (
                get_active_window() == original_window
                and send_paste()
            ):
                return

        write_clipboard(improved)

        QMessageBox.information(
            None,
            "Queen",
            "Could not safely replace the selection. "
            "Your improved text was copied. "
            "Please paste it manually."
        )


def start_hotkey():
    registered = user32.RegisterHotKey(
        None,
        HOTKEY_ID,
        MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT,
        ord("Q")
    )
    if not registered:
        print("Shortcut could not be registered.")
        return 2
    print("Queen is listening for Ctrl + Shift + Q")
    msg = wintypes.MSG()

    try:
        while True:
            result = user32.GetMessageW(
                ctypes.byref(msg), None, 0, 0
            )
            if result <= 0:
                break

            if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                handle_hotkey()
    finally:
        user32.UnregisterHotKey(None, HOTKEY_ID)


if __name__ == "__main__":
    raise SystemExit(start_hotkey())
