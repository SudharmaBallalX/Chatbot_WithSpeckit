import unittest
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

import chatbot


APP_PATH = str(Path(__file__).resolve().parents[1] / "app.py")


def button(app, label):
    return next(item for item in app.button if item.label == label)


class AppTests(unittest.TestCase):
    def test_starter_chat_switch_and_settings(self):
        with patch.object(chatbot, "get_response", return_value="**Reply**\n\n```python\nprint(1)\n```") as send:
            app = AppTest.from_file(APP_PATH).run()
            self.assertFalse(app.exception)
            starter = "Help me brainstorm ideas for a creative project."
            button(app, starter).click().run()
            self.assertFalse(app.exception)
            self.assertEqual(send.call_count, 1)
            self.assertEqual(send.call_args.args[0][-1]["content"], starter)
            self.assertEqual(len(app.chat_message), 2)
            first_chat = app.session_state["active_chat_id"]
            app.selectbox[0].select("gemini-2.5-flash").run()
            app.slider[0].set_value(0.3).run()
            button(app, "+ New Chat").click().run()
            self.assertNotEqual(first_chat, app.session_state["active_chat_id"])
            app.chat_input[0].set_value("Next chat").run()
            self.assertEqual(send.call_args.args[1:], ("gemini-2.5-flash", 0.3))
            button(app, starter[:40]).click().run()
            self.assertEqual(app.session_state["active_chat_id"], first_chat)
            self.assertEqual(len(app.chat_message), 2)

    def test_failed_request_is_safe_and_retryable(self):
        with patch.object(
            chatbot, "get_response",
            side_effect=[chatbot.ChatRequestError("Please check your connection."), "Recovered"],
        ) as send:
            app = AppTest.from_file(APP_PATH).run()
            app.chat_input[0].set_value("Hello").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.chat_message), 1)
            self.assertIn("Please check your connection.", app.error[0].value)
            button(app, "Retry").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(send.call_count, 2)
            self.assertEqual(len(app.chat_message), 2)
            self.assertEqual(app.chat_message[1].markdown[0].value, "Recovered")

    def test_blank_input_does_not_send(self):
        with patch.object(chatbot, "get_response") as send:
            app = AppTest.from_file(APP_PATH).run()
            app.chat_input[0].set_value("   ").run()
            self.assertFalse(app.exception)
            send.assert_not_called()
            self.assertIn("Please enter a message.", app.warning[0].value)


def test_missing_key_shows_setup_guidance_without_client(tmp_path):
    with patch.object(chatbot, "ENV_PATH", tmp_path / ".env"), patch.object(
        chatbot, "ChatGoogleGenerativeAI"
    ) as client:
        app = AppTest.from_file(APP_PATH).run()
        app.chat_input[0].set_value("Hello").run()
        assert not app.exception
        assert "GOOGLE_API_KEY" in app.error[0].value
        client.assert_not_called()
        assert len(app.chat_message) == 1
        assert button(app, "Retry")


@pytest.mark.parametrize("prompt", ["", " \t "])
def test_empty_input_is_not_sent(prompt):
    with patch.object(chatbot, "get_response") as send:
        app = AppTest.from_file(APP_PATH).run()
        app.chat_input[0].set_value(prompt).run()
        assert not app.exception
        send.assert_not_called()
        assert not app.chat_message
        assert app.warning[0].value == "Please enter a message."


@pytest.mark.parametrize("failure", ["invalid-key-detail", "network-failure-detail"])
def test_mid_chat_failure_preserves_history_and_excludes_failed_prompt(failure, caplog):
    with patch.object(chatbot, "get_api_key", return_value="fake-test-key"), patch.object(
        chatbot, "ChatGoogleGenerativeAI"
    ) as client:
        client.return_value.invoke.return_value.text = "First response"
        app = AppTest.from_file(APP_PATH).run()
        app.chat_input[0].set_value("First prompt").run()
        client.return_value.invoke.side_effect = RuntimeError(failure)
        app.chat_input[0].set_value("Failed prompt").run()
        assert not app.exception
        assert len(app.chat_message) == 3
        assert "Check your API key and network" in app.error[0].value
        assert failure not in app.error[0].value
        assert "fake-test-key" not in app.error[0].value
        assert failure not in caplog.text
        assert "fake-test-key" not in caplog.text

        client.return_value.invoke.side_effect = None
        client.return_value.invoke.return_value.text = "Next response"
        app.chat_input[0].set_value("Next prompt").run()
        history = client.return_value.invoke.call_args.args[0]
        assert [message.content for message in history[1:]] == [
            "First prompt", "First response", "Next prompt"
        ]
        assert len(app.chat_message) == 5


def test_retry_uses_updated_session_settings():
    with patch.object(
        chatbot, "get_response",
        side_effect=[chatbot.ChatRequestError("Please try again."), "Recovered"],
    ) as send:
        app = AppTest.from_file(APP_PATH).run()
        app.chat_input[0].set_value("Hello").run()
        app.selectbox[0].select("gemini-2.5-flash").run()
        app.slider[0].set_value(0.3).run()
        button(app, "Retry").click().run()
        assert not app.exception
        assert send.call_args.args[1:] == ("gemini-2.5-flash", 0.3)
        assert len(app.chat_message) == 2


def test_retry_after_mid_chat_failure_preserves_previous_exchange():
    with patch.object(
        chatbot, "get_response",
        side_effect=["First response", chatbot.ChatRequestError("Please try again."), "Recovered"],
    ) as send:
        app = AppTest.from_file(APP_PATH).run()
        app.chat_input[0].set_value("First prompt").run()
        app.chat_input[0].set_value("Second prompt").run()
        button(app, "Retry").click().run()
        assert not app.exception
        assert [message.markdown[0].value for message in app.chat_message] == [
            "First prompt", "First response", "Second prompt", "Recovered"
        ]
        assert [message["content"] for message in send.call_args.args[0]] == [
            "First prompt", "First response", "Second prompt"
        ]


if __name__ == "__main__":
    unittest.main()
