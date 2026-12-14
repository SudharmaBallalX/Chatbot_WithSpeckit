# Gemini Chatbot Constitution

## Core Principles

### 0. Keep It Simple and Local-First
Prefer straightforward solutions that run locally with minimal setup and dependencies. Keep application state local to the session unless a feature explicitly requires persistence. Do not require additional hosted services for ordinary use; Gemini requests still require network access.

### 1. Protect API Secrets
The Gemini API key must be stored only in the project’s `.env` file and loaded exclusively from that file by server-side Python code. Never hard-code or expose API keys or other secrets in UI code, logs, or commits. Keep `.env` out of version control.

### 2. Reuse the Existing Gemini Backend
Reuse and cleanly integrate with the existing `chatbot.py` for Gemini client setup and backend behavior. Do not duplicate Gemini client initialization or configuration in other modules.

### 3. Separate Streamlit UI and Backend
Build the frontend with Streamlit (`streamlit`). Keep UI code in `app.py` and Gemini backend logic in `chatbot.py`, connected through a clear interface. The UI must not configure or initialize the Gemini client directly.

### 4. Handle Inputs and Failures Clearly
Handle missing or invalid API keys and network/API errors gracefully, with clear user-facing messages in the UI. Validate empty inputs and guide the user to enter a message without making a Gemini request. Never expose API keys, secrets, or sensitive internal details in UI messages or logs.

### 5. Verify Behavior
Include focused unit tests where applicable for new or changed behavior, especially configuration validation, backend calls, and error handling. Mock external Gemini calls when testing locally, and never require a real API key in tests.

## Governance
Changes to the chatbot must follow these principles. If a proposed change conflicts with this constitution, revise the change or explicitly amend this document before implementation.
