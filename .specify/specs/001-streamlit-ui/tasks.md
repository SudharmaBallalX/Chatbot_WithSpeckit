# Implementation Tasks: Gemini-Inspired Streamlit Chat Frontend

Work in phase order, building on the existing implementation. Checked items are implemented in the current code; unchecked items still need work or verification. Keep the UI in `app.py`, Gemini logic in `chatbot.py`, and the terminal entry point working.

## 1. Setup

- [x] **T001 — Add runtime dependencies.** List `streamlit`, `python-dotenv`, `langchain-google-genai`, and `langchain-core` in `requirements.txt`.
- [x] **T002 — Confirm configuration contract.** Use `GOOGLE_API_KEY` from `.env` and ensure `.env` is ignored by Git.
- [x] **T021 — Add pytest.** Add `pytest` to `requirements.txt` and install the declared dependencies.
- [x] **T022 — Check Python compatibility.** Confirm dependency resolution and the app/tests work on Python 3.11 and the project's current supported Python version; adjust compatible dependency constraints if needed.

## 2. Backend Integration

- [x] **T003 — Make `chatbot.py` import-safe.** Keep terminal prompting behind the main guard so importing the module does not start the CLI.
- [x] **T004 — Add backend configuration validation.** Read `GOOGLE_API_KEY` from `.env` with `python-dotenv` on the server and reject missing or empty values before client construction or requests.
- [x] **T005 — Expose a reusable Gemini request interface.** Reuse `ChatGoogleGenerativeAI`; accept conversation messages, model, and temperature and return response text without duplicating client setup in `app.py`.
- [x] **T006 — Handle backend failures safely.** Distinguish configuration and request failures and surface safe errors instead of raw exception details or success-shaped fallback responses.

## 3. UI Layout and Session State

- [x] **T007 — Initialize current-session state.** In `app.py`, store chats, active chat, session-wide model/temperature, messages, and request status in Streamlit session state.
- [x] **T008 — Build sidebar chat controls.** Provide “New Chat”, session chat switching, and model/temperature settings applied to subsequent requests.
- [x] **T009 — Build the welcome screen.** Render the centered greeting and four clickable starter prompts for an empty chat.
- [x] **T010 — Build the conversation view.** Render user and assistant messages using `st.chat_message` and Markdown, with a bottom `st.chat_input`.
- [x] **T011 — Unify prompt submission.** Route starter cards and typed input through one flow; reject whitespace-only prompts and submit starter prompts immediately.
- [x] **T012 — Add response loading state.** Show a spinner and disable submission, retry, chat, and settings controls while processing.
- [x] **T013 — Verify visual styling.** Check the minimalist layout, contrast, message distinction, and controls in both light and dark themes and at narrow widths; adjust `app.py` if needed.

## 4. Error Handling

- [x] **T014 — Show setup guidance.** When `.env` or `GOOGLE_API_KEY` is missing/empty, show an actionable UI message and do not call Gemini.
- [x] **T015 — Show request errors and preserve history.** Show a friendly error and retry control, retain prior messages and the failed prompt, and exclude failed prompts from later separate request history.
- [x] **T016 — Verify secret-safe output.** Test that configuration and simulated invalid-key/network errors do not expose keys or raw exception details in UI messages or application logs.

## 5. Verification

- [x] **T017 — Test backend behavior.** Run the existing tests under pytest and add focused cases for import safety, missing/blank keys, multi-turn calls, invalid-key/network failures, and safe error output. Mock Gemini; never require a real key.
- [x] **T018 — Test session and input behavior.** Use Streamlit `AppTest` to verify blank input, immediate starter submission, new/switch chat history, model/temperature changes, failed-prompt exclusion, and retry after mid-chat errors.
- [x] **T023 — Test in-flight controls.** Verify a delayed mocked response shows loading, prevents duplicate submission, and disables chat and settings controls until completion.
- [x] **T019 — Run the Streamlit app.** Check the welcome screen, chat thread, Markdown/code blocks, loading indicator, sidebar, and safe error states in a local session.
- [x] **T020 — Run project checks.** Run `python -m pytest`, `python -m pip check`, and relevant Python checks; resolve issues introduced by the implementation.

Verification: 16 pytest cases passed on Python 3.11.9 and 3.14.10; `pip check` passed on both. The local browser checks used a delayed mock backend, not a live Gemini API request.
