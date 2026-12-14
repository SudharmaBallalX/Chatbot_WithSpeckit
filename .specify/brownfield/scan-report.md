# Brownfield Scan Report

## Scope and evidence

Scanned the current project on 2026-11-27 without modifying application code. The `.env` file's contents were not read or printed, and no live Gemini request was made. Findings are based on the source, project documents, Git status/ignore checks, installed dependencies, and the existing tests.

## 1. Existing Capabilities & Architecture

### Files and entry points

| File | Current role |
| --- | --- |
| [app.py](../../app.py) | Streamlit entry point (`streamlit run app.py`); owns widgets, display, request orchestration, and session state. |
| [chatbot.py](../../chatbot.py) | Import-safe Gemini backend and terminal entry point (`python chatbot.py`). |
| [.env](../../.env) | Project-local configuration file read by the backend; its contents were not inspected. |
| [.gitignore](../../.gitignore) | Ignores `.env`. |
| [requirements.txt](../../requirements.txt) | Lists runtime dependencies without version constraints. |
| [README.md](../../README.md) | Documents setup, both entry points, and session-only chat state. |
| [test_app.py](../../tests/test_app.py), [test_chatbot.py](../../tests/test_chatbot.py) | `unittest` backend tests and Streamlit `AppTest` interaction tests. |
| [constitution.md](../memory/constitution.md), [spec.md](../specs/001-streamlit-ui/spec.md), [plan.md](../specs/001-streamlit-ui/plan.md), [tasks.md](../specs/001-streamlit-ui/tasks.md) | Project rules and Streamlit feature documentation. The task checklist is still entirely unchecked, even though substantial implementation and tests exist. |
| `venv/`, `__pycache__/` | Local virtual environment and generated Python bytecode. |

### Runtime flow

1. The Streamlit script initializes session state and renders a welcome screen with four starter prompts, a chat input, and sidebar chat/model/temperature controls.
2. `new_chat()` creates a session-local chat ID; `submit_prompt()` validates input, adds a pending user message, and triggers a rerun. Chat messages, statuses, active chat, and settings are held in `st.session_state`; there is no durable storage.
3. The UI builds request history and calls `chatbot.get_response(messages, model, temperature)` with a spinner. Successful responses are rendered using `st.chat_message` and Markdown; failed user messages show a retry button.
4. `get_api_key()` reads `GOOGLE_API_KEY` from the project-root `.env` using `python-dotenv`. `get_response()` adds the fixed system prompt, converts user/assistant messages to LangChain message objects, constructs `ChatGoogleGenerativeAI`, and invokes it synchronously. The backend creates a client per request.
5. `main()` provides a separate terminal chat loop that calls the same backend function. Importing the module does not start the loop.

### Dependencies

The manifest lists `streamlit`, `python-dotenv`, `langchain-core`, `langchain-google-genai`, `langchain`, and `langchain-openai`. The first four are directly used by the current application; the latter two are listed but not directly imported by the inspected app/backend. Installed versions checked: Streamlit 1.67.0, LangChain Core 1.8.5, LangChain Google GenAI 4.5.3, and python-dotenv 1.2.4. `pip check` reports no broken installed requirements. Because the manifest is unpinned, a future install may resolve different versions.

## 2. Security & Secret Hygiene

- **Current protection:** The backend reads the key from `.env` only, with interpolation disabled and no fallback to an ambient `GOOGLE_API_KEY`. The UI does not configure a Gemini client or read the key. Missing/empty keys and client/request failures produce generic application messages; backend exceptions from Gemini are suppressed rather than displayed directly.
- **Ignore coverage:** `git check-ignore -v .env` confirms that the current `.gitignore` rule matches `.env`, and `git ls-files -- .env` returned no tracked file. The rule covers that filename, not other secret-bearing filenames such as `.env.local`; generated `__pycache__` is also currently untracked and not covered by this rule. Ignore rules do not protect force-added files or secrets stored elsewhere.
- **Repository status limitation:** Git reports the project files, including `.gitignore`, as untracked and there are no commits to inspect. This scan cannot establish whether a key was previously exposed outside this repository. Ensure the ignore rule is included in any future commit and inspect staged changes before committing.
- **Residual disclosure risks:** Application-generated request errors are sanitized, but the code does not configure or test redaction of third-party library logs, telemetry, or unexpected exceptions outside the guarded request path. Users can also enter sensitive text into chat, which is displayed in the UI and sent to the model. Review deployment access, logging levels, and data handling before exposing the app to others.
- **No authentication is implemented** in the inspected app. A publicly reachable deployment could allow others to use the server's configured key; deployment access controls are outside the current code.

## 3. QA & Change Risks

### Verified

- `python -m unittest discover -s tests -v`: **6 tests passed** using the project virtual environment. Tests cover missing/empty keys and file-only precedence, multi-turn backend conversion/settings, sanitized request failures, starter submission/chat switching/settings, whitespace input, and retry after a mocked failure.
- `python -m pip check`: **no broken requirements found**. A local Streamlit server responded to its health endpoint and the welcome screen was inspected in a browser.
- These checks use mocked model responses; they do not establish that the configured key works or that any model is available to the account.

### Gaps and risks

- No automated live-provider contract test verifies response shape, model availability, invalid-key behavior, or network failure behavior with the installed SDK. The default model is the existing `gemini-3.5-flash-lite`; availability was not verified. Errors from an unavailable model are currently indistinguishable from other request failures.
- No automated browser-level checks cover both themes, narrow viewports, Markdown/code visual rendering, or the spinner and disabled controls during a delayed request. The test suite also does not exercise unreadable/malformed `.env` files, empty model responses, multiple failed messages, or errors after a successful multi-turn exchange.
- A failed prompt remains in the displayed thread but is excluded from subsequent request history. If the user sends later messages and then retries an earlier failure, its response is inserted before those later messages even though those later responses were generated without that exchange. This can make displayed chronology differ from the history used to generate later responses.
- Request handling and UI rendering are coupled through mutable message dictionaries, status strings, `busy`, and Streamlit reruns. Changes to message shape or retry behavior must keep the UI history filter, backend interface, and both entry points consistent. The UI disables controls while busy, but interrupted or unexpected errors around pending state are not explicitly tested.
- All conversation text is retained in session memory and all successful history is resent on each turn. Long chats can increase memory use, latency, request size, and model context-limit failures; there is no truncation policy.
- The unchecked task checklist does not reliably represent the current implementation or verification status and should be reconciled separately.

## 4. Next-Feature Spec Seed: Per-Chat System Prompts

**Goal:** Allow a user to customize the assistant's instructions for each chat while retaining the existing default behavior and session-only storage.

**Proposed behavior**

- A sidebar editor shows the active chat's system prompt, initially `SYSTEM_PROMPT`; saving a non-empty value affects subsequent requests in that chat only.
- Switching chats restores that chat's prompt; a new chat starts with the existing default. Existing messages are not regenerated or rewritten.
- Reject whitespace-only prompts with a clear message. Keep the current fixed default for the terminal interface unless the user explicitly changes it through a future CLI feature.
- Treat prompts as conversation data, not API credentials; do not put the key in the editor or logs. Keep the API key and client initialization server-side in the existing backend.

**Likely touchpoints**

- [app.py](../../app.py): per-chat state, editor, validation, and passing the active prompt to the backend.
- [chatbot.py](../../chatbot.py): add an optional system-prompt argument to the existing backend interface and use it to create the `SystemMessage`; preserve the current default for existing callers.
- [test_app.py](../../tests/test_app.py) and [test_chatbot.py](../../tests/test_chatbot.py): test defaults, per-chat isolation, validation, subsequent-request behavior, and CLI-compatible backend defaults.
- [README.md](../../README.md) and a new feature spec under `.specify/specs/`: document the control, session scope, and acceptance criteria.

**Acceptance seed:** Given two chats, changing the system prompt in one leaves the other unchanged; the next request uses the changed prompt; a new chat and unchanged terminal caller use the existing default; and blank values do not trigger requests or replace valid instructions.
