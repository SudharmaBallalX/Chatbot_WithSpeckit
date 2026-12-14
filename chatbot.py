from pathlib import Path
from typing import Sequence, TypedDict

from dotenv import dotenv_values
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI


DEFAULT_MODEL = "gemini-3.5-flash-lite"
SYSTEM_PROMPT = "You are a helpful AI assistant. Answer clearly and simply."
ENV_PATH = Path(__file__).resolve().parent / ".env"


class ChatMessage(TypedDict):
    role: str
    content: str


class ConfigurationError(Exception):
    """The Gemini API key is unavailable."""


class ChatRequestError(Exception):
    """A Gemini request failed."""


def get_api_key() -> str:
    try:
        if not ENV_PATH.is_file():
            raise ConfigurationError("Add GOOGLE_API_KEY to the project .env file.")
        key = dotenv_values(ENV_PATH, interpolate=False).get("GOOGLE_API_KEY")
    except (OSError, UnicodeError):
        raise ConfigurationError("Could not read the project .env file.") from None
    if not key or not key.strip():
        raise ConfigurationError("Add GOOGLE_API_KEY to the project .env file.")
    return key.strip()


def get_response(
    messages: Sequence[ChatMessage], model: str = DEFAULT_MODEL, temperature: float = 0.7
) -> str:
    key = get_api_key()
    history = [SystemMessage(content=SYSTEM_PROMPT)]
    for message in messages:
        if message["role"] == "user":
            history.append(HumanMessage(content=message["content"]))
        elif message["role"] == "assistant":
            history.append(AIMessage(content=message["content"]))
        else:
            raise ValueError("Unsupported chat message role.")

    try:
        client = ChatGoogleGenerativeAI(
            model=model, google_api_key=key, temperature=temperature
        )
        response = client.invoke(history)
        text = response.text
        if not text:
            raise ChatRequestError("Gemini returned an empty response.")
        return text
    except Exception:
        raise ChatRequestError(
            "Gemini could not respond. Check your API key and network, then try again."
        ) from None


def main() -> None:
    messages: list[ChatMessage] = []
    print("Gemini LangChain Chatbot (type 'exit' to stop)")
    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            print("Bot: Goodbye!")
            break
        if not user_input.strip():
            print("Please enter a message.")
            continue
        prompt: ChatMessage = {"role": "user", "content": user_input}
        try:
            answer = get_response([*messages, prompt])
        except (ConfigurationError, ChatRequestError) as error:
            print(f"Error: {error}")
            continue
        messages.extend([prompt, {"role": "assistant", "content": answer}])
        print("Bot:", answer)


if __name__ == "__main__":
    main()
