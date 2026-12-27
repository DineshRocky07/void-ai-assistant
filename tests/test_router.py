import os
import unittest
from unittest.mock import patch

import router


class RouterTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"AI_MODE": "auto", "GEMINI_API_KEY": "dummy"})
        cloud = patch.object(router, "ask_cloud", return_value="cloud")
        local = patch.object(router, "ask_local", return_value="local")
        for mock in (env, cloud, local):
            self.addCleanup(mock.stop)
        env.start()
        self.cloud = cloud.start()
        self.local = local.start()

    def test_local_stays_private(self):
        os.environ["AI_MODE"] = "LOCAL"
        self.assertEqual(router.ask_ai("hello"), "local")
        self.cloud.assert_not_called()

    def test_auto_cloud(self):
        self.assertEqual(router.ask_ai("hello"), "cloud")
        self.local.assert_not_called()

    def test_missing_key(self):
        del os.environ["GEMINI_API_KEY"]
        self.assertEqual(router.ask_ai("hello"), "local")
        os.environ["AI_MODE"] = "cloud"
        with self.assertRaises(ValueError):
            router.ask_ai("hello")
        self.cloud.assert_not_called()

    def test_unavailable(self):
        self.cloud.side_effect = router.Timeout(message="offline", model="test", llm_provider="gemini")
        self.assertEqual(router.ask_ai("hello"), "local")
        self.local.assert_called_once_with("hello")

    def test_bug_is_visible(self):
        self.cloud.side_effect = TypeError("bug")
        with self.assertRaises(TypeError):
            router.ask_ai("hello")
        self.local.assert_not_called()

    def test_cloud_only(self):
        os.environ["AI_MODE"] = "cloud"
        self.assertEqual(router.ask_ai("hello"), "cloud")
        self.local.assert_not_called()

    def test_invalid_mode(self):
        os.environ["AI_MODE"] = "typo"
        with self.assertRaises(ValueError):
            router.ask_ai("hello")
        self.cloud.assert_not_called()
        self.local.assert_not_called()
