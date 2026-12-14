# Implementation Plan: Gemini-Inspired Streamlit Chat Frontend

## Scope and Baseline

- Target Python 3.11 and later, with a simple local Streamlit app and session-only chat state.
- `app.py` and an import-safe `chatbot.py` already exist. Build on them rather than creating a second Gemini integration; preserve the existing terminal entry point.
- Implement against [spec.md](./spec.md) and the project [constitution](../../memory/constitution.md), including the clarified input, error, and session-control edge cases.

## Architecture

- `app.py` owns Streamlit rendering, widgets, session state, and user-facing status/error messages. It does not initialize Gemini clients or read the API key.
- `chatbot.py` owns server-side environment loading, API-key validation, Gemini client configuration, and request execution. Keep the module import-safe so importing it does not start the command-line input loop.
- Reuse the existing `ChatGoogleGenerativeAI` integration, which uses the Gemini SDK through `langchain-google-genai`, rather than initializing another Gemini client. The backend interface accepts the selected model, temperature, and conversation messages and returns the response text.
- Use `python-dotenv` in `chatbot.py` to read `.env` server-side. Use the existing `GOOGLE_API_KEY` key name; do not fall back to an ambient environment variable.
- Validate the key before constructing or invoking the client. Raise or return an explicit backend error that the UI can translate into a safe, friendly message; do not log the key, request secrets, or raw exception details.

## Session State

Initialize session state once, with a fresh chat and default settings:

```python
st.session_state["chats"] = {
    "<chat_id>": {
        "title": "New Chat",
        "messages": [
            {"role": "user", "content": "..."},
            {"role": "assistant", "content": "..."},
        ],
    },
}
st.session_state["active_chat_id"] = "<chat_id>"
st.session_state["model"] = "<supported Gemini model>"
st.session_state["temperature"] = 0.7
```

- Retain submitted user messages with pending, failed, or complete status and add assistant messages only on success. Exclude failed messages from later request history; allow retry without adding a false assistant response.
- Use stable, session-local chat IDs. Derive a chat title from its first submitted prompt when appropriate.
- Track the pending request and busy state across Streamlit reruns. While busy, disable submission, retry, chat switching, new-chat creation, and settings controls; clear the busy state after success or failure.
- Treat model and temperature as session-wide settings. Capture their values for each request; changes made after a request finishes apply to later requests, including retries.
- Preserve settings and all chat histories while switching chats and creating new chats during the current session; persistence across sessions is out of scope.

## Request and UI Flow

1. `app.py` initializes chat/settings state, then renders the sidebar and selected chat.
2. Empty chats show the centered welcome greeting and 3–4 starter prompt buttons; chats with messages show the conversation using `st.chat_message`.
3. Both `st.chat_input` and starter cards submit through one UI handler. Reject whitespace-only text without a backend call.
4. The handler records the user prompt, displays a thinking state with `st.spinner`, and calls the backend interface in `chatbot.py` with the selected model, temperature, and conversation history.
5. On success, record and render the assistant response as Markdown. On failure, retain the failed prompt and prior conversation, render a safe friendly message, and offer retry. Do not treat the failed prompt as successful history for a separate later request.
6. Sidebar controls create a new chat, select an existing current-session chat, and update the model/temperature for subsequent requests.

## Dependencies

Update `requirements.txt` to include the runtime packages used by the app and existing backend:

- `streamlit` — chat UI and session state.
- `python-dotenv` — already listed; load `.env` from the backend.
- `langchain-google-genai` — Gemini model integration already imported by `chatbot.py`.
- `langchain-core` — message types and core interfaces imported by the backend.
- `pytest` — test runner for existing and new tests; list it in `requirements.txt` for a simple local setup.

Keep existing requirements unless implementation confirms a package is unused and its removal is in scope. Select dependency versions compatible with Python 3.11+; do not add a second Gemini client library. Install dependencies from `requirements.txt` before running the app or tests.

## Verification Approach

- Run `python -m pytest` against the existing `unittest` tests and focused new tests where practical; mock Gemini calls and never use a real API key.
- Verify import safety, missing/empty `.env` key handling, successful multi-turn request construction, safe invalid-key/network errors, and secret-safe messages.
- Exercise Streamlit session flows with `AppTest`: whitespace rejection, starter submission, failed request and retry, exclusion of failed prompts from later history, chat switching, and model/temperature changes.
- Run the app locally with Streamlit and verify welcome/starter flows, chat switching, new chats, settings, loading/disabled state, and Markdown/code rendering in light and dark themes.
- Inspect user-facing errors and logs to ensure no API key or sensitive exception details are exposed.
