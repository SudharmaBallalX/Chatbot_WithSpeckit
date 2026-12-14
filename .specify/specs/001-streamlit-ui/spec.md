# Specification: Gemini-Inspired Streamlit Chat Frontend

## Overview

Create a minimalist, dark-mode-friendly Streamlit chat frontend backed by the existing `chatbot.py`. The frontend lives in `app.py`; Gemini client setup and requests remain in `chatbot.py`. Conversations and settings need only persist for the lifetime of the current Streamlit session.

## User Stories

### US1: Start a conversation
As a user opening the app, I want a welcoming screen with useful starter prompts so I can begin chatting with one click.

### US2: Chat with Gemini
As a user, I want a readable conversation thread and a clear indication that Gemini is responding so I can follow the exchange and know when to expect a reply.

### US3: Manage chats and settings
As a user, I want to start a new chat, return to another chat in this session, and adjust the model and temperature so I can manage my conversations and response style.

### US4: Recover from setup or request errors
As a user, I want friendly and actionable feedback when configuration or a request fails so I understand what happened without seeing sensitive information.

## Functional Requirements

### Welcome screen

- **FR1.1** Show the greeting “Hello, how can I help you today?” centered in the main content area when the selected chat has no messages.
- **FR1.2** Show 3–4 clickable starter prompt cards on the welcome screen.
- **FR1.3** Selecting a starter prompt must submit that exact prompt immediately through the same backend flow as a typed message; the user must not need to copy it into the input or press another submit control.
- **FR1.4** After submission, show the selected prompt and Gemini’s response in the chat thread.

### Chat thread

- **FR2.1** Display the selected conversation in a clean, centered thread that visually distinguishes user messages from Gemini responses.
- **FR2.2** Render Gemini responses as Markdown, including readable fenced code blocks.
- **FR2.3** Provide a bottom `st.chat_input` for entering and submitting messages.
- **FR2.4** Show a visible loading/thinking state while waiting for a response. Prevent accidental duplicate submission while that request is in progress.
- **FR2.5** Retain each conversation’s messages while switching between chats in the current Streamlit session.
- **FR2.6** Treat whitespace-only input as empty: do not call the backend, and show a friendly prompt to enter a message if feedback is needed.

### Sidebar controls

- **FR3.1** Provide a “New Chat” button that creates and selects a fresh, empty conversation without deleting other chats in the current session.
- **FR3.2** Show the chats available in the current session in the sidebar and allow the user to switch the selected conversation.
- **FR3.3** Provide sidebar settings for the Gemini model and temperature. Display the active values and apply setting changes to subsequent requests; do not silently change existing messages.
- **FR3.4** Keep chat history and settings scoped to the current session; persistence across browser sessions is not required.

### Styling and error handling

- **FR4.1** Use a clean, minimalist visual style inspired by Gemini, with a dark-mode-friendly palette, legible contrast, and clear visual hierarchy. The app must remain usable when the browser or Streamlit theme is light.
- **FR4.2** If `.env` or the Gemini API key is missing, show a friendly, actionable setup message in the UI and do not send a request.
- **FR4.3** If the API key is invalid or a Gemini/network request fails, show a friendly, actionable error in the UI and allow the user to try again.
- **FR4.4** Do not display or log API keys, secrets, or sensitive internal exception details. Keep Gemini client configuration and API calls in `chatbot.py`; `app.py` must call the backend through a clear interface.
- **FR4.5** A failed request must not be presented as a successful Gemini response. Preserve the conversation’s prior messages and make retrying possible.

## Acceptance Criteria

### AC1: Welcome screen and starter prompts

- Given a new or empty chat is selected, when the app renders, then the centered greeting and 3–4 clickable starter prompt cards are visible.
- Given the welcome screen is visible, when the user selects a starter card, then its prompt is added as a user message and submitted immediately without a second action.
- Given the prompt request succeeds, when the response arrives, then the chat view shows the user prompt and Gemini response and no longer shows the empty-chat welcome screen.

### AC2: Chat thread and response state

- Given a chat contains messages, when it is selected, then user and Gemini messages are visually distinct and the thread is centered and readable.
- Given Gemini returns Markdown and fenced code, when the response is rendered, then formatting and code blocks are readable rather than displayed as unformatted raw markup.
- Given the user submits a non-empty message through `st.chat_input`, while the backend is processing, then a visible thinking/loading indicator appears and duplicate submission is prevented.
- Given a message contains only whitespace, when the user submits it, then no Gemini request is made and the user receives clear guidance to enter a message.

### AC3: Sidebar and session behavior

- Given one or more chats exist, when the sidebar renders, then each current-session chat can be selected.
- Given an existing chat is selected, when the user clicks “New Chat”, then a fresh empty chat becomes selected and the existing chat remains available with its messages intact.
- Given the user switches away from a chat and later selects it again in the same session, then its messages are still present.
- Given the user changes model or temperature in the sidebar, when they submit the next message, then that request uses the selected settings.

### AC4: Styling and errors

- Given the app is opened in dark or light browser/Streamlit theme, then text, controls, cards, and messages remain legible and usable with a minimalist, dark-mode-friendly appearance.
- Given `.env` or the API key is unavailable, when the user attempts to chat, then a friendly setup message is shown and no request is sent.
- Given the API key is invalid or a network/API call fails, when the request is made, then a friendly error is shown, no false assistant success message is added, prior messages remain intact, and the user can retry.
- Given any configuration or API error occurs, then no API key, secret, or sensitive internal exception detail appears in the UI or logs.
- Given the frontend handles a chat action, then UI code in `app.py` uses the backend interface in `chatbot.py` and does not initialize a separate Gemini client.

## Edge-Case Clarifications

- **Empty input:** Reject empty or whitespace-only prompts with a clear message. Do not add a chat message or make a Gemini request.
- **Request in progress:** Disable starter cards, chat input, retry, chat switching, new-chat creation, and settings controls while a response is being generated. An attempted duplicate action must not submit another request.
- **Missing configuration:** Read `GOOGLE_API_KEY` only from the project `.env` file. If the file or key is missing, empty, or whitespace-only, show actionable setup guidance and do not call Gemini.
- **Invalid key:** A non-empty key may only be rejected when a request reaches Gemini. Show a friendly error suggesting that the user check the key; never display the key or raw exception details.
- **Mid-chat request failure:** Preserve existing conversation messages and the failed user prompt, display an error rather than an assistant response, and allow retry. Failed prompts must not be sent as successful conversation history in later, separate requests.
- **Chat and settings changes:** After a request finishes, users may create or switch chats without losing current-session history. Model and temperature are session-level settings; changing them affects subsequent requests, including retries, but does not change completed messages or an in-flight request.

## Edge-Case Acceptance Criteria

- Given a whitespace-only prompt, when it is submitted, then the UI requests a non-empty message, no message is added, and no backend request is made.
- Given a response is being generated, when a starter card or other submission control is activated, then no duplicate request is sent; chat and settings controls remain unavailable until generation finishes.
- Given `.env` is missing or `GOOGLE_API_KEY` is missing or blank, when a prompt is submitted, then the UI shows setup guidance and no Gemini request is sent.
- Given a non-empty but invalid key, or a network/API failure after prior successful messages, when a request fails, then prior messages and the failed prompt remain visible, a safe error is shown, and retry is available without a false assistant message.
- Given a failed prompt followed by a separate new prompt, when the new request is sent, then the failed prompt is excluded from that request's successful conversation history.
- Given a completed request, when the user changes chats or settings, then prior chats remain intact and the next request uses the currently selected model and temperature.