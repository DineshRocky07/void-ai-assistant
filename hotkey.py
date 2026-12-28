import ctypes
from ctypes import wintypes
from clipboard_tools import read_clipboard
from writing_preview import WritingPreview
from writing_confirm import WritingConfirm
from PySide6.QtWidgets import QDialog


user32 = ctypes.windll.user32
HOTKEY_ID = 1
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312


def handle_hotkey():
    text = read_clipboard()

    if not text.strip():
        print("Clipboard is empty.")
        return

    confirm = WritingConfirm(text)

    if confirm.exec() == QDialog.DialogCode.Accepted:

        selected_text = confirm.editor.toPlainText()

        if not selected_text.strip():
            return

        window = WritingPreview(selected_text)
        window.exec()


def start_hotkey():
    registered = user32.RegisterHotKey(
        None,
        HOTKEY_ID,
        MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT,
        ord("Q")
    )
    if not registered:
        print("Shortcut could not be registered.")
        return
    print("Queen is listening for Ctrl + Shift + Q")
    msg = wintypes.MSG()

    try:
        while True:
            result = user32.GetMessageW(
                ctypes.byref(msg), None, 0, 0
            )
            if result <= 0:
                break

            if msg.message == WM_HOTKEY:
                handle_hotkey()
    finally:
        user32.UnregisterHotKey(None, HOTKEY_ID)


if __name__ == "__main__":
    start_hotkey()
