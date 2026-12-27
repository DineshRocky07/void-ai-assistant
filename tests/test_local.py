import io
import json
import unittest
from unittest.mock import patch

from local_chat import ask_local


@patch("local_chat.build_opener")
class LocalTests(unittest.TestCase):
    def test_local_request(self, opener):
        send = opener.return_value.open
        send.return_value = io.BytesIO(b'{"response":" READY "}')
        self.assertEqual(ask_local("hello", "test"), "READY")
        request = send.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/generate")
        self.assertEqual(json.loads(request.data),
                         {"model": "test", "prompt": "hello", "stream": False, "think": False})

    def test_empty_prompt(self, opener):
        with self.assertRaises(ValueError):
            ask_local(" ")
        opener.assert_not_called()

    def test_missing_answer(self, opener):
        opener.return_value.open.return_value = io.BytesIO(b"{}")
        with self.assertRaises(ValueError):
            ask_local("hello")

    def test_offline_server(self, opener):
        opener.return_value.open.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            ask_local("hello")
        opener.return_value.open.assert_called_once()


class LocalModelTests(unittest.TestCase):
    @patch.dict("os.environ", {"LOCAL_MODEL": "ollama/qwen3:1.7b", "OLLAMA_MODEL": ""})
    def test_litellm_prefix(self):
        from local_chat import local_model_name
        self.assertEqual(local_model_name(), "qwen3:1.7b")

    @patch.dict("os.environ", {"OLLAMA_MODEL": "custom:latest"})
    @patch("langchain_litellm.ChatLiteLLM")
    def test_chat_transport(self, model):
        from local_chat import local_agent_model
        local_agent_model()
        self.assertEqual(model.call_args.kwargs["model"], "ollama_chat/custom:latest")
        self.assertEqual(model.call_args.kwargs["api_base"], "http://127.0.0.1:11434")
