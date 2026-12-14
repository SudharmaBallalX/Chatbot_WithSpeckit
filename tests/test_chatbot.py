import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pytest

import chatbot


class BackendTests(unittest.TestCase):
    def test_key_must_be_present_in_project_env(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            with patch.object(chatbot, "ENV_PATH", path), patch.dict(
                os.environ, {"GOOGLE_API_KEY": "ambient-key"}
            ):
                with self.assertRaises(chatbot.ConfigurationError):
                    chatbot.get_api_key()
                path.write_text("GOOGLE_API_KEY=\n", encoding="utf-8")
                with self.assertRaises(chatbot.ConfigurationError):
                    chatbot.get_api_key()
                path.write_text('GOOGLE_API_KEY="   "\n', encoding="utf-8")
                with self.assertRaises(chatbot.ConfigurationError):
                    chatbot.get_api_key()
                path.write_text("GOOGLE_API_KEY=file-key\n", encoding="utf-8")
                self.assertEqual(chatbot.get_api_key(), "file-key")

    @patch.object(chatbot, "get_api_key", return_value="test-key")
    @patch.object(chatbot, "ChatGoogleGenerativeAI")
    def test_multi_turn_request_uses_settings(self, client, _key):
        client.return_value.invoke.return_value.text = "**Hello**"
        messages = [
            {"role": "user", "content": "First"},
            {"role": "assistant", "content": "Reply"},
            {"role": "user", "content": "Next"},
        ]
        self.assertEqual(chatbot.get_response(messages, "test-model", 0.3), "**Hello**")
        client.assert_called_once_with(model="test-model", google_api_key="test-key", temperature=0.3)
        history = client.return_value.invoke.call_args.args[0]
        self.assertEqual([message.content for message in history[1:]], ["First", "Reply", "Next"])

    @patch.object(chatbot, "get_api_key", return_value="test-key")
    @patch.object(chatbot, "ChatGoogleGenerativeAI")
    def test_request_errors_do_not_expose_exception_details(self, client, _key):
        client.return_value.invoke.side_effect = RuntimeError("secret-in-exception")
        with self.assertRaises(chatbot.ChatRequestError) as caught:
            chatbot.get_response([{"role": "user", "content": "Hello"}])
        self.assertNotIn("secret-in-exception", str(caught.exception))
        self.assertTrue(caught.exception.__suppress_context__)


def test_import_does_not_initialize_client_or_read_input():
    code = (
        "import builtins; "
        "from unittest.mock import patch; "
        "builtins.input = lambda *args: (_ for _ in ()).throw(AssertionError('input')); "
        "patcher = patch('langchain_google_genai.ChatGoogleGenerativeAI', "
        "side_effect=AssertionError('client')); "
        "patcher.start(); import chatbot"
    )
    subprocess.run([sys.executable, "-c", code], check=True, timeout=30)


@pytest.mark.parametrize("failure", ["invalid-key-detail", "network-failure-detail"])
def test_request_failure_does_not_log_or_expose_details(failure, caplog):
    with patch.object(chatbot, "get_api_key", return_value="fake-test-key"), patch.object(
        chatbot, "ChatGoogleGenerativeAI"
    ) as client:
        client.return_value.invoke.side_effect = RuntimeError(failure)
        with pytest.raises(chatbot.ChatRequestError) as caught:
            chatbot.get_response([{"role": "user", "content": "Hello"}])
    assert failure not in str(caught.value)
    assert "fake-test-key" not in str(caught.value)
    assert failure not in caplog.text
    assert "fake-test-key" not in caplog.text


if __name__ == "__main__":
    unittest.main()
