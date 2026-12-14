# Gemini Chat

## Setup

Install the dependencies with `python -m pip install -r requirements.txt`. Create a `.env` file in the project directory containing `GOOGLE_API_KEY=your-key` (replace the placeholder with your Gemini API key). Keep this file private and do not commit it.

Run the interface with `streamlit run app.py`. Chats and settings remain available within the current Streamlit session only. Choose a model available to your Gemini account in the sidebar.

The original terminal interface is also available with `python chatbot.py`.

Run the local tests with `python -m pytest`. Tests mock Gemini requests and do not require a real API key.
