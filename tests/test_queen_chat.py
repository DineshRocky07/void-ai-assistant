import unittest
from unittest.mock import patch

from queen_chat import respond


class ChatTests(unittest.TestCase):
    @patch("queen_chat.ask_local", return_value="Hello")
    def test_local_context(self, call):
        history = [{"question": str(i) + " marker", "answer": "ok"} for i in range(5)]
        self.assertEqual(respond(dict(text="Hi", history=history, mode="local")), "Hello")
        prompt = call.call_args.args[0]
        self.assertNotIn("0 marker", prompt)
        self.assertIn("4 marker", prompt)

    @patch("queen_chat.ask_local")
    def test_rejects_bad_input(self, call):
        for mode, text in [("bad", "hi"), ("local", " ")]:
            with self.assertRaises(ValueError):
                respond(dict(mode=mode, text=text))
        call.assert_not_called()

    @patch.dict("os.environ", {})
    @patch("router.ask_ai", return_value="Hi")
    def test_cloud_uses_router(self, call):
        self.assertEqual(respond(dict(mode="cloud", text="hello")), "Hi")
        call.assert_called_once()
