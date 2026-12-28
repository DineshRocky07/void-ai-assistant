import unittest
from unittest.mock import patch
from types import SimpleNamespace

from pc_checks import requested_checks
from queen_stream import stream


class Checks(unittest.TestCase):
    @patch("queen_stream.cloud_stream", side_effect=AssertionError)
    @patch("queen_stream.local_stream", side_effect=AssertionError)
    @patch("pc_checks.psutil.cpu_percent", return_value=12)
    @patch("pc_checks.psutil.virtual_memory", return_value=SimpleNamespace(
        total=16e9, available=0.7e9, percent=95.8))
    @patch("pc_checks.shutil.disk_usage", return_value=(500e9, 480e9, 20e9))
    def test_local_report(self, disk, *_):
        for question in ("can you check my ram and storge pealse",
                         "Why is my laptop slow?", "free space? Check RAM too"):
            events = list(stream("Auto", question, []))
            self.assertEqual([v for k,v in events if k=="tool"],
                             ["check_system_health", "check_storage"])
            report = "".join(v for k,v in events if k=="text")
            self.assertIn("95.8%", report)
            self.assertIn("20.0 GB free", report)
        disk.side_effect = PermissionError
        answer = str(list(stream("Cloud", "Check RAM and storage", [])))
        self.assertIn("unavailable", answer)
        self.assertIn("95.8%", answer)

    def test_intent(self):
        for text in ("What is RAM?", "Rewrite: my laptop is slow", "My space story"):
            self.assertFalse(requested_checks(text))
        self.assertEqual(requested_checks("Which apps use the most RAM?")[-1].__name__,
                         "top_memory_apps")
