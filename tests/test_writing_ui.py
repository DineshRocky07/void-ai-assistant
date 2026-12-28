import unittest
from PySide6.QtWidgets import QDialog
from unittest.mock import patch


class WritingUI(unittest.TestCase):
    def test_confirm(self):
        from PySide6.QtWidgets import QApplication, QLabel, QPushButton
        from writing.writing_confirm import WritingConfirm
        app = QApplication.instance() or QApplication([])
        dialog = WritingConfirm("sample")
        dialog.show()
        app.processEvents()
        self.assertTrue(dialog.findChild(QLabel, "title").isVisible())
        self.assertTrue(dialog.findChild(QLabel, "note").wordWrap())
        self.assertEqual(dialog.editor.toPlainText(), "sample")
        dialog.findChild(QPushButton, "cancel").click()
        self.assertFalse(dialog.isVisible())
        self.assertEqual(dialog.result(), QDialog.DialogCode.Rejected)

    def test_preview(self):
        from PySide6.QtTest import QTest
        from writing.writing_preview import WritingPreview
        with patch("writing.ai_worker.refine_text", return_value="Improved") as refine, \
             patch("writing.writing_preview.write_clipboard") as copy:
            dialog = WritingPreview("sample")
            dialog.show()
            self.assertTrue(dialog.worker.wait(3000))
            QTest.qWait(50)
            refine.assert_called_once_with("sample")
            self.assertEqual(dialog.editor.toPlainText(), "Improved")
            dialog.editor.setPlainText("Edited")
            dialog.copy_button.click()
            copy.assert_called_once_with("Edited")
            self.assertEqual(dialog.result(), QDialog.DialogCode.Accepted)

    def test_hotkey_actions(self):
        from writing import hotkey
        from unittest.mock import Mock
        # Cancel, Copy, Replace and lost focus must all end after one preview.
        for result, focus in [(0, True), (1, True), (2, True), (2, False)]:
            with self.subTest(result=result, focus=focus), patch.multiple(
                hotkey, WritingConfirm=Mock(), WritingPreview=Mock(),
                capture_selection=Mock(return_value="sample"),
                get_active_window=Mock(return_value=42),
                restore_window=Mock(return_value=focus), send_paste=Mock(return_value=True),
                write_clipboard=Mock(), QMessageBox=Mock()
            ):
                confirm = hotkey.WritingConfirm.return_value
                confirm.exec.return_value = QDialog.DialogCode.Accepted
                confirm.editor.toPlainText.return_value = "sample"
                preview = hotkey.WritingPreview.return_value
                preview.exec.return_value = result
                preview.editor.toPlainText.return_value = "edited"
                hotkey.handle_hotkey()
                hotkey.WritingConfirm.assert_called_once_with("sample")
                hotkey.WritingPreview.assert_called_once_with("sample")
                preview.exec.assert_called_once()
                self.assertEqual(hotkey.send_paste.call_count, int(result == 2 and focus))
                if result == 2 and not focus:
                    hotkey.write_clipboard.assert_called_once_with("edited")
                    hotkey.QMessageBox.information.assert_called_once()

    def test_registration_failure(self):
        from writing import hotkey
        with patch.object(hotkey, "user32") as api, patch("builtins.print"):
            api.RegisterHotKey.return_value = 0
            self.assertEqual(hotkey.start_hotkey(), 2)
            api.GetMessageW.assert_not_called()

    def test_unregister_on_error(self):
        from writing import hotkey
        with patch.object(hotkey, "user32") as api, patch("builtins.print"):
            api.RegisterHotKey.return_value = 1
            api.GetMessageW.side_effect = OSError
            with self.assertRaises(OSError):
                hotkey.start_hotkey()
            api.UnregisterHotKey.assert_called_once_with(None, hotkey.HOTKEY_ID)
