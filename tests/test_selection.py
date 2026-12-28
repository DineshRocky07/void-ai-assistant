import ctypes
import unittest
from unittest.mock import patch

from writing import selection


class Capture(unittest.TestCase):
    def setUp(self):
        self.api = self.enterContext(patch.object(selection, "user32"))
        self.api.GetForegroundWindow.return_value = 42
        self.api.GetAsyncKeyState.return_value = 0
        self.api.SendInput.return_value = 4
        self.read = self.enterContext(patch.object(selection, "read_clipboard", return_value="sample"))

    def test_fresh_copy(self):
        self.api.GetClipboardSequenceNumber.side_effect = [8, 9]
        self.assertEqual(selection.capture_selection(), "sample")
        count, events, size = self.api.SendInput.call_args.args
        self.assertEqual(count, 4)
        self.assertEqual(size, 40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28)
        self.assertEqual([(e.data.keyboard.key, e.data.keyboard.flags) for e in events],
                         [(17, 0), (67, 0), (67, 2), (17, 2)])

    def test_focus_change(self):
        self.api.GetForegroundWindow.side_effect = [42, 43]
        self.assertEqual(selection.capture_selection(), "")
        self.api.SendInput.assert_not_called()

    def test_stale_clipboard(self):
        self.api.GetClipboardSequenceNumber.return_value = 8
        with patch.object(selection.time, "monotonic", side_effect=[0, 0, 0.1, 1]):
            self.assertEqual(selection.capture_selection(), "")
        self.read.assert_not_called()

    def test_copy_blocked(self):
        self.api.SendInput.return_value = 0
        self.assertEqual(selection.capture_selection(), "")
        self.read.assert_not_called()
