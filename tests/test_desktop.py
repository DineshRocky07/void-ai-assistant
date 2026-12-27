import os
import tempfile
import unittest
from unittest.mock import patch
from queen_stream import stream, mood


class Routing(unittest.TestCase):
    @patch.dict(os.environ, {"CLOUD_MODEL":"dummy", "GEMINI_API_KEY":"fake"})
    @patch("queen_stream.local_stream", return_value=["local"])
    @patch("queen_stream.cloud_stream", side_effect=TimeoutError)
    def test_auto_and_private(self, cloud, local):
        self.assertEqual(list(stream("Local", "hello", []))[-1], ("text", "local"))
        cloud.assert_not_called()
        self.assertEqual(list(stream("Auto", "hi", []))[-1], ("text", "local"))
        with self.assertRaises(TimeoutError):
            list(stream("Cloud", "hi", []))

    def test_moods(self):
        self.assertEqual([mood(x) for x in ("good night","happy","sad","hello")], [5,2,3,0])


class Desktop(unittest.TestCase):
    def test_click_enter_send_and_reset(self):
        from PySide6.QtCore import Qt, QSettings
        from PySide6.QtWidgets import QApplication
        from PySide6.QtTest import QTest
        from queen_desktop import Queen
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as folder:
            q = Queen(QSettings(folder+"/test.ini", QSettings.IniFormat))
            q.show()
            c = q.chat
            QTest.mouseClick(q, Qt.LeftButton)
            self.assertTrue(c.isVisible())
            with patch("queen_desktop.stream", return_value=[("model","demo"),("text","Hi"),("text"," Rocky")]):
                for trigger in ("Enter", "Send"):
                    c.entry.setPlainText("Hello")
                    if trigger == "Enter":
                        QTest.keyClick(c.entry, Qt.Key_Return)
                    else:
                        QTest.mouseClick(c.send, Qt.LeftButton)
                    for i in range(100):
                        QTest.qWait(15)
                        if not c.busy:
                            break
                    self.assertEqual(c.last,"Hi Rocky")
                    self.assertEqual(c.model.text(),"demo")
                self.assertEqual(len(c.turns),2)
                c.mode.setCurrentText("Auto")
                self.assertFalse(c.turns)
                self.assertFalse(c.copy.isEnabled())
                QTest.keyClick(c.entry, Qt.Key_Return, Qt.ShiftModifier)
                self.assertIn("\n", c.entry.toPlainText())
                c.theme.click()
                self.assertTrue(c.dark)
                c.close()
                QTest.mouseClick(q, Qt.LeftButton)
                self.assertTrue(c.isVisible())
            c.hide()
            q.hide()
            q.timer.stop()
            app.processEvents()
