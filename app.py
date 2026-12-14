from uuid import uuid4

import streamlit as st

from chatbot import DEFAULT_MODEL, ChatRequestError, ConfigurationError, get_response


STARTER_PROMPTS = (
    "Help me brainstorm ideas for a creative project.",
    "Explain a complex topic in simple terms.",
    "Help me write a friendly professional email.",
    "Give me a Python coding challenge.",
)
MODELS = (DEFAULT_MODEL, "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.5-pro")


def new_chat() -> None:
    chat_id = str(uuid4())
    st.session_state.chats[chat_id] = {"title": "New Chat", "messages": []}
    st.session_state.active_chat_id = chat_id


def submit_prompt(prompt: str) -> None:
    if st.session_state.busy:
        return
    if not prompt.strip():
        st.session_state.input_error = "Please enter a message."
        st.rerun()
    chat = st.session_state.chats[st.session_state.active_chat_id]
    if not chat["messages"]:
        chat["title"] = prompt.strip().replace("\n", " ")[:40]
    chat["messages"].append({"role": "user", "content": prompt, "status": "pending"})
    st.session_state.input_error = ""
    st.session_state.busy = True
    st.rerun()


st.set_page_config(page_title="Gemini Chat", page_icon="✦")
if "chats" not in st.session_state:
    st.session_state.chats = {}
    new_chat()
if "busy" not in st.session_state:
    st.session_state.busy = False
if "input_error" not in st.session_state:
    st.session_state.input_error = ""

st.markdown(
    """
    <style>
    .block-container { max-width: 860px; padding-top: 3rem; }
    .welcome { text-align: center; padding: 3rem 0 2rem; }
    .welcome h1 { font-size: 2rem; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.title("Gemini Chat")
    if st.button("+ New Chat", disabled=st.session_state.busy, use_container_width=True):
        new_chat()
        st.session_state.input_error = ""
        st.rerun()
    st.subheader("Chats")
    for chat_id, item in st.session_state.chats.items():
        if st.button(
            item["title"],
            key=f"chat-{chat_id}",
            disabled=st.session_state.busy,
            type="primary" if chat_id == st.session_state.active_chat_id else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_chat_id = chat_id
            st.session_state.input_error = ""
            st.rerun()
    st.subheader("Settings")
    st.selectbox("Model", MODELS, key="model", disabled=st.session_state.busy)
    st.slider(
        "Temperature", 0.0, 2.0, 0.7, 0.1, key="temperature",
        disabled=st.session_state.busy,
    )

chat = st.session_state.chats[st.session_state.active_chat_id]
if not chat["messages"]:
    st.markdown(
        '<div class="welcome"><h1>Hello, how can I help you today?</h1></div>',
        unsafe_allow_html=True,
    )
    columns = st.columns(2)
    for index, prompt in enumerate(STARTER_PROMPTS):
        if columns[index % 2].button(
            prompt, key=f"starter-{index}", disabled=st.session_state.busy,
            use_container_width=True,
        ):
            submit_prompt(prompt)
else:
    for index, message in enumerate(chat["messages"]):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("status") == "failed":
                st.error(message["error"])
                if st.button("Retry", key=f"retry-{index}", disabled=st.session_state.busy):
                    message["status"] = "pending"
                    st.session_state.busy = True
                    st.rerun()

if st.session_state.input_error:
    st.warning(st.session_state.input_error)

prompt = st.chat_input("Ask Gemini anything", disabled=st.session_state.busy)
if prompt is not None:
    submit_prompt(prompt)

if st.session_state.busy:
    pending = next(message for message in chat["messages"] if message.get("status") == "pending")
    pending_index = chat["messages"].index(pending)
    history = [
        {"role": message["role"], "content": message["content"]}
        for message in chat["messages"][:pending_index + 1]
        if message is pending or message.get("status") not in ("failed", "pending")
    ]
    with st.chat_message("assistant"):
        with st.spinner("Gemini is thinking..."):
            try:
                answer = get_response(history, st.session_state.model, st.session_state.temperature)
            except (ConfigurationError, ChatRequestError) as error:
                pending["status"] = "failed"
                pending["error"] = str(error)
            else:
                pending["status"] = "complete"
                pending.pop("error", None)
                chat["messages"].insert(pending_index + 1, {"role": "assistant", "content": answer})
            finally:
                st.session_state.busy = False
    st.rerun()
