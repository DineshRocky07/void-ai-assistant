import unittest
from PySide6.QtWidgets import QDialog
from unittest.mock import patch


class WritingUI(unittest.TestCase):
    def test_confirm(self):
        from PySide6.QtWidgets import QApplication, QLabel, QPushButton
        from writing_confirm import WritingConfirm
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
        from writing_preview import WritingPreview
        with patch("ai_worker.refine_text", return_value="Improved") as refine, \
             patch("writing_preview.write_clipboard") as copy:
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
