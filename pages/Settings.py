"""Settings page — configure API keys, models, and preferences."""
import os
import streamlit as st
from dotenv import load_dotenv, set_key, find_dotenv

st.set_page_config(page_title="Settings · College Chatbot", page_icon="⚙️", layout="wide")
load_dotenv()

st.title("⚙️ Settings")
st.caption("Configure API keys, model preferences, and chatbot behavior.")

env_path = find_dotenv() or ".env"

st.subheader("🔑 API Keys")
google_key = st.text_input(
    "Google Gemini API Key",
    value=os.getenv("GOOGLE_API_KEY", ""),
    type="password",
    help="Get one at https://aistudio.google.com/apikey",
)
openai_key = st.text_input(
    "OpenAI API Key (optional)",
    value=os.getenv("OPENAI_API_KEY", ""),
    type="password",
)

st.subheader("🤖 Model")
model = st.selectbox(
    "Gemini Model",
    ["gemini-2.5-flash", "gemini-1.5-pro", "gemini-2.0-flash-exp"],
    index=0,
)

if st.button("💾 Save Settings", type="primary"):
    try:
        if not os.path.exists(env_path):
            with open(env_path, "w") as f:
                f.write("")
        if google_key:
            set_key(env_path, "GOOGLE_API_KEY", google_key)
        if openai_key:
            set_key(env_path, "OPENAI_API_KEY", openai_key)
        set_key(env_path, "GEMINI_MODEL", model)
        st.success("Settings saved! Restart the app to apply changes.")
    except Exception as e:
        st.error(f"Failed to save: {e}")

st.divider()
st.subheader("📖 About")
st.markdown("""
**Smart College Chatbot** v1.0  
Built with Streamlit, LangChain, Google Gemini, FAISS, and HuggingFace embeddings.

- 💬 Conversational RAG over your college PDFs
- 🌐 English / Hindi support
- 🎙️ Voice input + 🔊 TTS output
- 📊 Analytics dashboard
""")
